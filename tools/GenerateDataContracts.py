#!/usr/bin/env python3
# Generate the bounded data/job wire schema catalog from the pinned public Python SDK.
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

REFERENCE = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
EXPECTEDFINGERPRINT = "bbacb482237a61a549badbb1ec62d27cc3f7febec6ce29911a101ec6c3fbec62"
ROOTPATTERNS = ("batch*.py", "eval*.py", "vector_store*.py", "fine_tuning/**/*.py",
                "evals/**/*.py", "vector_stores/**/*.py", "graders/**/*.py",
                "*file_chunking_strategy*.py")
PRIMITIVES = {"Any": "any", "object": "any", "str": "string", "int": "integer",
              "float": "number", "bool": "boolean", "None": "null", "StrictStr": "string", "StrictInt": "integer", "StrictFloat": "number", "StrictBool": "boolean"}
LISTTYPES = {"List", "list", "Iterable", "Sequence", "SequenceNotStr", "Set", "set"}
MAPTYPES = {"Dict", "dict", "Mapping"}

class CatalogError(Exception):
    pass


def Symbol(node):
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


def Compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def ReadUnder(root, relative):
    candidate = (root / relative).resolve(strict=True)
    if not candidate.is_relative_to(root) or not candidate.is_file() or candidate.stat().st_size > 8 * 1024 * 1024:
        raise CatalogError(f"Invalid public source path: {relative}")
    return candidate.read_text(encoding="utf-8")


def Args(node):
    return list(node.slice.elts) if isinstance(node.slice, ast.Tuple) else [node.slice]


def Unwrap(annotation):
    required = None
    fieldMeta = []
    while isinstance(annotation, ast.Subscript):
        name = Symbol(annotation.value)
        if name in {"Required", "NotRequired"}:
            required = name == "Required"
            annotation = annotation.slice
        elif name == "Annotated":
            fields = Args(annotation)
            annotation = fields[0]
            fieldMeta.extend(fields[1:])
        else:
            break
    return annotation, required, fieldMeta


def FieldFacts(field, typedDict, total):
    annotation, override, metadata = Unwrap(field.annotation)
    required = total if typedDict else field.value is None
    if override is not None:
        required = override
    explicit = set()
    for item in metadata + [field.value]:
        if not isinstance(item, ast.Call) or Symbol(item.func) not in {"PropertyInfo", "FieldInfo", "Field"}:
            continue
        opts = {kw.arg: kw.value for kw in item.keywords}
        for key in ("alias", "serialization_alias"):
            if key in opts:
                value = opts[key]
                if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
                    raise CatalogError(f"Nonliteral alias on {field.target.id}")
                explicit.add(value.value)
        if not typedDict and item is field.value:
            default = opts.get("default")
            if default is None and item.args:
                default = item.args[0]
            required = (default is None and "default_factory" not in opts) or (
                isinstance(default, ast.Constant) and default.value is Ellipsis)
    if len(explicit) > 1:
        raise CatalogError(f"Conflicting aliases on {field.target.id}")
    return next(iter(explicit), field.target.id), required, annotation


class Catalog:
    def __init__(self, upstream):
        self.root = upstream.resolve(strict=True)
        self.documents = {}
        self.modules = {}
        self.entries = {}
        self.rules = []
        self.interned = {}
        self.named = {}
        self.classes = set()
        self.typedRecords = {}
        self.aliases = set()
        self.rootModules = []
        self.routes = []
        self.pageRules = {}

    def Add(self, **rule):
        key = Compact(rule)
        if key not in self.interned:
            self.interned[key] = len(self.rules)
            self.rules.append(rule)
        return self.interned[key]

    def Load(self, module):
        if module in self.modules:
            return self.modules[module]
        if not module.startswith("openai.types.") and module != "openai.types":
            raise CatalogError(f"Non-model import requested: {module}")
        rel = "src/" + module.replace(".", "/")
        source = rel + ".py"
        if not (self.root / source).is_file():
            source = rel + "/__init__.py"
        text = ReadUnder(self.root, source)
        self.documents[source] = text
        tree = ast.parse(text, filename=source)
        package = module if source.endswith("/__init__.py") else module.rsplit(".", 1)[0]
        imports = {}
        definitions = {}
        for item in tree.body:
            if isinstance(item, ast.ImportFrom):
                target = item.module or ""
                if item.level:
                    target = importlib.util.resolve_name("." * item.level + target, package)
                for alias in item.names:
                    if alias.name == "*":
                        raise CatalogError(f"Unresolved star import in {module}")
                    imports[alias.asname or alias.name] = (target, alias.name)
            elif isinstance(item, ast.ClassDef):
                definitions[item.name] = item
            elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name) and Symbol(item.annotation) == "TypeAlias":
                definitions[item.target.id] = item.value
            elif isinstance(item, ast.Assign) and len(item.targets) == 1 and isinstance(item.targets[0], ast.Name):
                target = item.targets[0].id
                if (not target.startswith("_") and isinstance(item.value, (ast.Name, ast.Subscript, ast.BinOp))) or (isinstance(item.value, ast.Call) and Symbol(item.value.func) == "TypedDict"):
                    definitions[target] = item.value
        result = (imports, definitions)
        self.modules[module] = result
        return result

    def Resolve(self, module, name):
        if name in PRIMITIVES:
            return self.Add(kind=PRIMITIVES[name])
        path = module + "." + name
        if path in self.named:
            return self.named[path]
        imports, definitions = self.Load(module)
        if name not in definitions:
            if name not in imports:
                raise CatalogError(f"Unknown type {path}")
            target, original = imports[name]
            if target in ("typing", "typing_extensions") and original in PRIMITIVES:
                return self.Add(kind=PRIMITIVES[original])
            rule = self.Resolve(target, original)
            self.named[path] = rule
            return rule
        item = definitions[name]
        slot = len(self.rules)
        self.named[path] = slot
        self.rules.append(None)
        if isinstance(item, ast.Call) and Symbol(item.func) == "TypedDict":
            if len(item.args) != 2 or not isinstance(item.args[1], ast.Dict):
                raise CatalogError(f"Nonliteral functional TypedDict for {path}")
            typedFields = []
            total = not any(kw.arg == "total" and isinstance(kw.value, ast.Constant) and kw.value.value is False for kw in item.keywords)
            for key, ann in zip(item.args[1].keys, item.args[1].values):
                if not isinstance(key, ast.Constant) or not isinstance(key.value, str):
                    raise CatalogError(f"Nonliteral functional field key in {path}")
                inner, override, _ = Unwrap(ann)
                typedFields.append({"name": key.value, "required": total if override is None else override, "rule": self.Expression(module, inner)})
            self.classes.add(path)
            self.typedRecords[slot] = True
            self.rules[slot] = {"kind":"record", "fields":typedFields}
        elif isinstance(item, ast.ClassDef):
            self.classes.add(path)
            typed = any(Symbol(base) == "TypedDict" for base in item.bases)
            ordinary = any(Symbol(base) == "BaseModel" for base in item.bases)
            inherited = []
            for base in item.bases:
                if Symbol(base) in {"TypedDict", "BaseModel", "Generic"}:
                    continue
                child = self.Expression(module, base)
                parent = self.RecordIndex(child)
                inherited.append(self.rules[parent])
                if self.typedRecords[parent]:
                    typed = True
                else:
                    ordinary = True
            if typed and ordinary:
                raise CatalogError(f"Mixed TypedDict and model bases on {path}")
            if not typed and not ordinary and not inherited:
                raise CatalogError(f"Unsupported model base on {path}")
            total = not any(kw.arg == "total" and isinstance(kw.value, ast.Constant) and kw.value.value is False
                            for kw in item.keywords)
            fields = {}
            for parent in inherited:
                for field in parent["fields"]:
                    fields[field["name"]] = field
            for field in item.body:
                if not isinstance(field, ast.AnnAssign):
                    continue
                if not isinstance(field.target, ast.Name):
                    raise CatalogError(f"Unsupported field target in {path}")
                name, required, ann = FieldFacts(field, typed, total)
                if name in fields and not inherited:
                    raise CatalogError(f"Duplicate wire key {path}.{name}")
                try:
                    fields[name] = {"name": name, "required": required, "rule": self.Expression(module, ann)}
                except CatalogError as error:
                    raise CatalogError(f"{path}.{name}: {error}") from error
            self.typedRecords[slot] = typed
            self.rules[slot] = {"kind": "record", "fields": list(fields.values())}
        else:
            self.aliases.add(path)
            self.rules[slot] = {"kind": "reference", "child": self.Expression(module, item)}
        return slot

    def RecordIndex(self, slot):
        seen = set()
        while slot not in seen:
            seen.add(slot)
            rule = self.rules[slot]
            if rule is None:
                break
            if rule["kind"] == "record":
                return slot
            if rule["kind"] != "reference":
                break
            slot = rule["child"]
        raise CatalogError("Inherited rule is not a completed record")

    def RecordRule(self, slot):
        return self.rules[self.RecordIndex(slot)]

    def Expression(self, module, expr):
        if isinstance(expr, ast.Name):
            return self.Resolve(module, expr.id)
        if isinstance(expr, ast.Attribute):
            if Symbol(expr.value) in {"typing", "typing_extensions", "builtins"} and expr.attr in PRIMITIVES:
                return self.Add(kind=PRIMITIVES[expr.attr])
            raise CatalogError(f"Unsupported qualified expression: {ast.unparse(expr)}")
        if isinstance(expr, ast.Constant):
            if expr.value is None:
                return self.Add(kind="null")
            if isinstance(expr.value, str):
                return self.Expression(module, ast.parse(expr.value, mode="eval").body)
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.BitOr):
            return self.Add(kind="union", choices=[self.Expression(module, expr.left), self.Expression(module, expr.right)])
        if isinstance(expr, ast.Subscript):
            wrapper = Symbol(expr.value)
            args = Args(expr)
            if wrapper in {"Required", "NotRequired", "Annotated"}:
                return self.Expression(module, args[0])
            if wrapper == "Optional":
                return self.Add(kind="union", choices=[self.Expression(module, args[0]), self.Add(kind="null")])
            if wrapper == "Union":
                return self.Add(kind="union", choices=[self.Expression(module, arg) for arg in args])
            if wrapper == "Literal":
                values = [ast.literal_eval(arg) for arg in args]
                if any(type(v) is not str for v in values):
                    raise CatalogError("Pinned native literal validator expects string literals: review this change")
                return self.Add(kind="literal", values=values)
            if wrapper in LISTTYPES and len(args) == 1:
                return self.Add(kind="array", child=self.Expression(module, args[0]))
            if wrapper in MAPTYPES and len(args) == 2 and Symbol(args[0]) == "str":
                return self.Add(kind="map", child=self.Expression(module, args[1]))
        raise CatalogError(f"Unsupported annotation: {ast.unparse(expr)}")

    def PageRule(self, pageName, itemRule):
        key = (pageName,itemRule)
        if key in self.pageRules:
            return self.pageRules[key]
        source = "src/openai/pagination.py"
        if source not in self.documents:
            self.documents[source] = ReadUnder(self.root, source)
        tree = ast.parse(self.documents[source], filename=source)
        classes = [cls for cls in tree.body if isinstance(cls,ast.ClassDef) and cls.name == pageName]
        if len(classes) != 1:
            raise CatalogError(f"Unknown generic pagination wrapper {pageName}")
        fields = []
        for field in classes[0].body:
            if not isinstance(field, ast.AnnAssign):
                continue
            name, required, ann = FieldFacts(field,False,True)
            if (isinstance(ann,ast.Subscript) and Symbol(ann.value) == "List" and Symbol(ann.slice) == "_T"):
                child = self.Add(kind="array",child=itemRule)
            else:
                child = self.Expression("openai.types",ann)
            fields.append({"name":name,"required":required,"rule":child})
        if not any(f["name"] == "data" and f["required"] for f in fields):
            raise CatalogError(f"Page wrapper no longer has required data: {pageName}")
        result = self.Add(kind="record",fields=fields)
        self.pageRules[key] = result
        return result

    def ReadRoutes(self, sections):
        for section in sections:
            for line in section.splitlines():
                if not line.startswith('- <code title='):
                    continue
                match = re.match(r'- <code title="([a-z]+) ([^"]+)">([a-z_\.]+)<a href="\./([^"]+)">([^<]+)</a>\((.*?)\) -> <a href="\./([^"]+)">([^<]+)</a>',line)
                if not match:
                    raise CatalogError(f"Unrecognized API index operation: {line[:60]}")
                method,path,client,resourceFile,operation,args,responseFile,returnText = match.groups()
                if resourceFile not in self.documents:
                    self.documents[resourceFile] = ReadUnder(self.root,resourceFile)
                tree = ast.parse(self.documents[resourceFile],filename=resourceFile)
                actualReturns = {ast.unparse(methodDef.returns) for cls in tree.body if isinstance(cls,ast.ClassDef)
                    and any(Symbol(base) == "SyncAPIResource" for base in cls.bases) for methodDef in cls.body
                    if isinstance(methodDef,ast.FunctionDef) and methodDef.name == operation and methodDef.returns is not None}
                if actualReturns != {returnText}:
                    raise CatalogError(f"API index return differs from sync method source: {client}{operation}")
                returnExpr = ast.parse(returnText,mode="eval").body
                isPage = isinstance(returnExpr,ast.Subscript)
                className = Symbol(returnExpr.slice if isPage else returnExpr)
                module = responseFile[4:-3].replace("/",".")
                responseShape = module + "." + className
                if responseShape not in self.entries:
                    raise CatalogError(f"Unknown endpoint response type {responseShape}")
                responseRule = self.entries[responseShape]
                page = None
                if isPage:
                    page = Symbol(returnExpr.value)
                    responseRule = self.PageRule(page,responseRule)
                params = re.findall(r'href="(src/openai/types/[^"\s]+)"',args)
                requestShape = None
                if len(params) > 1:
                    raise CatalogError(f"Ambiguous request model for {client}{operation}")
                if params:
                    paramModule = params[0][4:-3].replace("/",".")
                    stem = paramModule.rsplit(".",1)[-1].replace("_","").casefold()
                    choices = [name for name in self.entries if name.startswith(paramModule + ".") and name.rsplit(".",1)[-1].casefold() == stem]
                    if len(choices) != 1:
                        raise CatalogError(f"Unknown endpoint params type {paramModule}")
                    requestShape = choices[0]
                self.routes.append({"name": client+operation, "method":method.upper(), "pathTemplate":path,
                    "requestShape":requestShape,"responseShape":responseShape,"responsePage":page,"responseRule":responseRule})
        if len({route["name"] for route in self.routes}) != len(self.routes):
            raise CatalogError("Duplicate operation name in source index")

    def Build(self):
        modelRoot = self.root / "src/openai/types"
        paths = sorted({path.relative_to(modelRoot).as_posix()
                        for pattern in ROOTPATTERNS for path in modelRoot.glob(pattern)
                        if path.name != "__init__.py"})
        for path in paths:
            module = "openai.types." + path[:-3].replace("/", ".")
            self.rootModules.append(module)
            _, definitions = self.Load(module)
            for name in definitions:
                self.entries[module + "." + name] = self.Resolve(module, name)
        groups = sorted({module.rsplit(".", 1)[0] for module in self.rootModules}, key=lambda value: (-value.count("."), value))
        rootEntries = dict(self.entries)
        for group in groups:
            imports, _ = self.Load(group)
            for exported, (source, original) in imports.items():
                target = source + "." + original
                if target in rootEntries and not exported.startswith("_"):
                    self.entries[group + "." + exported] = rootEntries[target]
        apiText = ReadUnder(self.root, "api.md")
        self.documents["api.md"] = apiText
        publicRefs = set()
        selected = []
        for section in re.split(r"(?m)^# ", apiText)[1:]:
            if section.splitlines()[0].strip() not in {"FineTuning", "Graders", "VectorStores", "Batches", "Evals"}:
                continue
            selected.append(section)
            for snippet in re.findall(r"```(?:python)?\n(from openai\.types[\s\S]*?)```", section):
                for stmt in ast.parse(snippet).body:
                    if isinstance(stmt, ast.ImportFrom):
                        for name in stmt.names:
                            publicRefs.add(stmt.module + "." + name.name)
        self.ReadRoutes(selected)
        absentRefs = publicRefs - self.entries.keys()
        if absentRefs:
            raise CatalogError(f"Missing indexed public refs: {sorted(absentRefs)}")
        if not publicRefs:
            raise CatalogError("API index extraction found no data/job references")
        if any(rule is None for rule in self.rules):
            raise CatalogError("Incomplete recursive graph")
        digest = hashlib.sha256()
        for name, source in sorted(self.documents.items()):
            digest.update(name.encode() + b"\0" + hashlib.sha256(source.encode()).digest())
        return {
            "reference": REFERENCE,
            "sourceSha256": digest.hexdigest(),
            "files": len(self.documents), "rootFiles": len(self.rootModules),
            "namedClasses": len(self.classes), "namedAliases": len(self.aliases),
            "scopeClassFields": sum(len(self.RecordRule(idx)["fields"]) for name,idx in rootEntries.items() if name in self.classes),
            "indexedPublicRefs": sorted(publicRefs), "rootEntries": len(rootEntries),
            "sourceFiles": sorted(self.documents),
            "entries": self.entries,
            "routes": self.routes,
            "rules": self.rules,
        }


def Render(data):
    payload = Compact(data)
    if '"#' in payload:
        raise CatalogError("Unsafe embedded raw string delimiter")
    return ('namespace openai\n\n// Generated from public pinned Python wire type declarations.\n'
            '// Regenerate with tools/GenerateDataContracts.py and verify the reported input hash.\n'
            'priv fn PinnedDataContractJson() -> str {\n    r#"' + payload + '"#\n}\n')


def Main(argv=None):
    parser = argparse.ArgumentParser(description="Build the data/job wire catalog without executing Python SDK imports.")
    parser.add_argument("--python-sdk", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--check", action="store_true", help="verify the output bytes without writing")
    args = parser.parse_args(argv)
    try:
        data = Catalog(args.python_sdk).Build()
        rendered = Render(data)
        print(Compact({key:data[key] for key in ("reference", "sourceSha256", "files", "rootFiles", "namedClasses", "namedAliases", "scopeClassFields", "rootEntries")} | {"entries":len(data["entries"]),"rules":len(data["rules"]),"routes":len(data["routes"])}))
        if data["sourceSha256"] != EXPECTEDFINGERPRINT:
            print("Input differs from the pinned source fingerprint; inspect changes before updating the reference/fingerprint.", file=sys.stderr)
            return 1
        if args.check:
            return 0 if args.output.read_bytes() == rendered.encode() else 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(rendered.encode())
        return 0
    except (OSError, ValueError, SyntaxError, CatalogError) as err:
        print(f"Cannot generate data contracts: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(Main())
