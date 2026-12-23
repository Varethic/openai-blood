#!/usr/bin/env python3
"""Compare selected job/data wire-field names without importing either SDK or accessing the network."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

PIN = "3e432ed070623e8b2ea7e131d06b297ca0d36b73"
PIN_INPUT_SHA256 = "4fbef6cf94e1f18071a0c03a235349222460e686c6342c623fc1599e00a74438"
FIELD_FILES = tuple(f"src/Models/{group}{kind}.blood" for group in
                    ("Batch", "FineTuning", "Eval", "VectorStore") for kind in ("Requests", "Responses"))
OPERATIONS = "src/Resources/PreparedDataOperations.blood"
REQUESTS = """batch_create_params CreateBatchRequest
batch_list_params ListBatchesQuery
fine_tuning/alpha/grader_validate_params ValidateFineTuningGraderRequest
fine_tuning/alpha/grader_run_params RunFineTuningGraderRequest
fine_tuning/checkpoints/permission_list_params ListCheckpointPermissionsQuery
fine_tuning/checkpoints/permission_retrieve_params GetCheckpointPermissionsQuery
fine_tuning/checkpoints/permission_create_params CreateCheckpointPermissionsRequest
fine_tuning/jobs/checkpoint_list_params ListFineTuningJobCheckpointsQuery
fine_tuning/job_list_events_params ListFineTuningJobEventsQuery
fine_tuning/job_list_params ListFineTuningJobsQuery
fine_tuning/job_create_params CreateFineTuningJobRequest
evals/runs/output_item_list_params ListEvalOutputItemsQuery
evals/run_list_params ListEvalRunsQuery
evals/run_create_params CreateEvalRunRequest
eval_list_params ListEvalsQuery
eval_update_params UpdateEvalRequest
eval_create_params CreateEvalRequest
vector_stores/file_batch_list_files_params ListVectorStoreFileBatchFilesQuery
vector_stores/file_batch_create_params CreateVectorStoreFileBatchRequest
vector_stores/file_list_params ListVectorStoreFilesQuery
vector_stores/file_update_params UpdateVectorStoreFileRequest
vector_stores/file_create_params CreateVectorStoreFileRequest
vector_store_search_params SearchVectorStoreRequest
vector_store_list_params ListVectorStoresQuery
vector_store_update_params UpdateVectorStoreRequest
vector_store_create_params CreateVectorStoreRequest"""
RESPONSES = """batch Batch
batch_error BatchError
batch_request_counts BatchRequestCounts
batch_usage BatchUsage
fine_tuning/fine_tuning_job FineTuningJob
fine_tuning/fine_tuning_job_event FineTuningJobEvent
fine_tuning/fine_tuning_job_wandb_integration FineTuningJobWandbIntegration
fine_tuning/fine_tuning_job_wandb_integration_object FineTuningJobWandbIntegrationObject
fine_tuning/jobs/fine_tuning_job_checkpoint FineTuningJobCheckpoint
fine_tuning/checkpoints/permission_create_response CheckpointPermission
fine_tuning/checkpoints/permission_list_response CheckpointPermission
fine_tuning/checkpoints/permission_retrieve_response CheckpointPermissions
fine_tuning/checkpoints/permission_delete_response DeletedCheckpointPermission
fine_tuning/alpha/grader_validate_response FineTuningGraderValidation
fine_tuning/alpha/grader_run_response FineTuningGraderResult
vector_store VectorStore
vector_store_deleted VectorStoreDeleted
vector_store_search_response VectorStoreSearchHit
vector_stores/vector_store_file VectorStoreFile
vector_stores/vector_store_file_deleted VectorStoreFileDeleted
vector_stores/file_content_response VectorStoreFileContent
vector_stores/vector_store_file_batch VectorStoreFileBatch
eval_create_response Eval
eval_retrieve_response Eval
eval_update_response Eval
eval_list_response Eval
eval_delete_response DeletedEval
evals/eval_api_error EvalAPIError
evals/run_create_response EvalRun
evals/run_retrieve_response EvalRun
evals/run_list_response EvalRun
evals/run_cancel_response EvalRun
evals/run_delete_response DeletedEvalRun
evals/runs/output_item_list_response EvalOutputItem
evals/runs/output_item_retrieve_response EvalOutputItem
fine_tuning/dpo_method FineTuningDpoMethod
fine_tuning/supervised_method FineTuningSupervisedMethod
fine_tuning/reinforcement_method FineTuningReinforcementMethod
fine_tuning/dpo_hyperparameters FineTuningDpoHyperparameters
fine_tuning/supervised_hyperparameters FineTuningSupervisedHyperparameters
fine_tuning/reinforcement_hyperparameters FineTuningReinforcementHyperparameters"""
# The pinned generated Python input models include these explicit URL arguments.
# A path occurrence counts only when this exact encoder and route are still present in Blood.
PATH_ARGUMENTS = {
    ("ListEvalOutputItemsQuery", "eval_id"): ("PrepareListEvalOutputItems", "evalId",
        "/evals/$evalIdSegment/runs/$runIdSegment/output_items"),
    ("ListVectorStoreFileBatchFilesQuery", "vector_store_id"): ("PrepareListVectorStoreFileBatchFiles", "vectorStoreId",
        "/vector_stores/$vectorStoreIdSegment/file_batches/$batchIdSegment/files"),
    ("UpdateVectorStoreFileRequest", "vector_store_id"): ("PrepareUpdateVectorStoreFile", "vectorStoreId",
        "/vector_stores/$vectorStoreIdSegment/files/$fileIdSegment"),
}
# Nested aliases that differ from their public Python attributes on the wire.
NESTED = (("fine_tuning/alpha/grader_run_response", "MetadataErrors", "FineTuningGraderResultMetadataErrors"),
          *((f"evals/run_{op}_response", "PerModelUsage", "EvalRunPerModelUsage")
            for op in ("create", "retrieve", "list", "cancel")))
LIMITATIONS = (
    "Mapped field names (top-level plus five named nested alias shapes), not all recursive types, defaults, nullability, "
    "method behavior, live requests, or all upstream resources. Aliases are counted per source type. "
    "A different source hash requires human review even if these named fields still match."
)


class AuditError(Exception):
    """The supplied input cannot be safely/meaningfully audited."""


def read_known(root: Path, relative: str) -> str:
    # Never discover arbitrary source files, follow an escaping symlink, read credentials, or load plugins.
    try:
        root = root.resolve(strict=True)
    except OSError as err:
        raise AuditError("The supplied checkout root is not accessible") from err
    parts = Path(relative).parts
    if not parts or Path(relative).is_absolute() or any(p.startswith(".") for p in parts):
        raise AuditError(f"Invalid audit path: {relative}")
    try:
        path = (root / relative).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise AuditError(f"Source outside checkout or not regular: {relative}")
        if path.stat().st_size > 8 * 1024 * 1024:
            raise AuditError(f"Input exceeds 8 MiB: {relative}")
        return path.read_text(encoding="utf-8")  # universal newlines: Windows and Linux match
    except OSError as err:
        raise AuditError(f"Cannot read the named source: {relative}") from err


def rows():
    return [(kind, *line.split()) for kind, block in (("request", REQUESTS), ("response", RESPONSES))
            for line in block.splitlines() if line.strip()]


def fingerprint(documents: dict[str, str]) -> str:
    result = hashlib.sha256()
    for name, source in sorted(documents.items()):
        result.update(name.encode("utf-8") + b"\0" + hashlib.sha256(source.encode("utf-8")).digest())
    return result.hexdigest()


def public_field_name(field: ast.AnnAssign) -> str:
    if not isinstance(field.target, ast.Name):
        raise AuditError("Unsupported Python annotated assignment")

    def symbol(node):
        return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None

    annotation = field.annotation
    while isinstance(annotation, ast.Subscript) and symbol(annotation.value) in {"Required", "NotRequired"}:
        annotation = annotation.slice
    metadata = [field.value]
    if (isinstance(annotation, ast.Subscript) and symbol(annotation.value) == "Annotated"
            and isinstance(annotation.slice, ast.Tuple)):
        metadata.extend(annotation.slice.elts[1:])
    explicit = set()
    # A nested Annotated item can carry its own alias. Only field-level metadata can rename this member.
    for node in metadata:
        if not (isinstance(node, ast.Call) and symbol(node.func) in {"Field", "FieldInfo", "PropertyInfo"}):
            continue
        for kw in node.keywords:
            if kw.arg in {"alias", "serialization_alias"}:
                if not isinstance(kw.value, ast.Constant) or not isinstance(kw.value.value, str):
                    raise AuditError(f"Nonliteral alias on {field.target.id}")
                explicit.add(kw.value.value)
    if len(explicit) > 1:
        raise AuditError(f"Ambiguous serialization aliases on {field.target.id}")
    return next(iter(explicit), field.target.id)


def py_fields(source: str, stem: str, exact_class: str | None = None) -> set[str]:
    # Parse syntax only: external imports and top-level code are never run.
    candidates = [c for c in ast.parse(source).body if isinstance(c, ast.ClassDef)
                  and ((exact_class is not None and c.name == exact_class) or (exact_class is None and
                      c.name.casefold() == stem.replace("_", "").casefold()))]
    if len(candidates) != 1:
        raise AuditError(f"Expected one concrete Python source class for {stem}")
    cls = candidates[0]
    if any(isinstance(base, ast.Name) and base.id not in {"TypedDict", "BaseModel"} for base in cls.bases):
        raise AuditError(f"Unsupported inherited fields on {cls.name}; review the mapping")
    names = [public_field_name(field) for field in cls.body if isinstance(field, ast.AnnAssign)]
    if not names or len(names) != len(set(names)):
        raise AuditError(f"Empty or duplicate Python fields in {cls.name}")
    return set(names)


def blood_fields(source: str) -> dict[str, set[str]]:
    result = {}
    for match in re.finditer(r"(?m)^pub struct (\w+)(?:<\w+>)?\s*\{\s*\n([\s\S]*?)^\}", source):
        name, body = match.groups()
        names = []
        alias = None
        for line in body.splitlines():
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            if line.startswith("@std.Json("):
                tag = re.search(r'\brename\s*:\s*"([^"]+)"', line)
                if tag:
                    alias = tag.group(1)
                continue
            field = re.match(r"pub\s+(\w+)\s*:", line)
            if not field:
                raise AuditError(f"Unrecognized Blood field syntax in {name}: {line[:60]}")
            names.append(alias or field.group(1))
            alias = None
        if alias is not None or not names or len(names) != len(set(names)) or name in result:
            raise AuditError(f"Empty/duplicate/unfinished Blood shape: {name}")
        result[name] = set(names)
    return result


def path_proven(source: str, operation: str, parameter: str, route: str) -> bool:
    match = re.search(r"(?ms)^pub fn " + re.escape(operation) + r"\((.*?)\) -> .*?\{\n(.*?)^\}", source)
    if not match:
        return False
    signature, body = match.groups()
    return bool(re.search(r"\b" + re.escape(parameter) + r":\s*str\b", signature)
                and re.search(r"\blet\s+" + re.escape(parameter) + r"Segment\s*=\s*EncodePathSegment\("
                              + re.escape(parameter) + r"\)\?", body)
                and re.search(r'\blet\s+path:\s*str\s*=\s*"' + re.escape(route) + r'"', body)
                and re.search(r"NewDataOperation<[^\n]+?>\(http\.Method\.\w+,\s*path,", body))


def compare(kind, stem, target, expected, actual, operations, bindings=PATH_ARGUMENTS):
    external = sorted(k for (name, k), route in bindings.items()
                      if name == target and k in expected and k not in actual and path_proven(operations, *route))
    return {"kind": kind, "upstream": stem, "blood": target, "python_fields": len(expected),
            "blood_fields": len(actual), "path_fields": external,
            "missing": sorted(expected - actual - set(external)), "extra": sorted(actual - expected)}


def analyze(upstream: Path, sdk: Path) -> dict:
    pairs = rows()
    documents = {"api.md": read_known(upstream, "api.md")}
    for _, stem, _ in pairs:
        name = f"src/openai/types/{stem}.py"
        if name not in documents:
            documents[name] = read_known(upstream, name)
    models = {}
    for path in FIELD_FILES:
        extracted = blood_fields(read_known(sdk, path))
        if models.keys() & extracted.keys():
            raise AuditError(f"Duplicate Blood struct in {path}")
        models.update(extracted)
    operations = read_known(sdk, OPERATIONS)
    findings = []
    for kind, stem, target in pairs:
        if target not in models:
            raise AuditError(f"Missing Blood model: {target}")
        expected = py_fields(documents[f"src/openai/types/{stem}.py"], stem.rsplit("/", 1)[-1])
        findings.append(compare(kind, stem, target, expected, models[target], operations))
    for stem, cls, target in NESTED:
        if target not in models:
            raise AuditError(f"Missing nested Blood model: {target}")
        expected = py_fields(documents[f"src/openai/types/{stem}.py"], stem, cls)
        findings.append(compare("nested", stem + ":" + cls, target, expected, models[target], operations))
    totals = {}
    for kind in ("request", "response", "nested"):
        group = [v for v in findings if v["kind"] == kind]
        totals[kind] = {"pairs": len(group), "python_fields": sum(r["python_fields"] for r in group),
                        "blood_fields": sum(r["blood_fields"] for r in group),
                        "path_fields": sum(len(r["path_fields"]) for r in group)}
    observed = fingerprint(documents)
    return {"reference_commit": PIN, "audited_upstream_files": len(documents),
            "expected_input_sha256": PIN_INPUT_SHA256, "actual_input_sha256": observed,
            "pinned_inputs_match": observed == PIN_INPUT_SHA256,
            "all_mapped_fields_match": all(not (r["missing"] or r["extra"]) for r in findings),
            "totals": totals, "pairs": findings, "limits": LIMITATIONS}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python-sdk", type=Path, required=True, help="explicit openai-python checkout root")
    parser.add_argument("--blood-sdk", type=Path, required=True, help="explicit openai-blood checkout root")
    parser.add_argument("--allow-upstream-change", action="store_true",
                        help="evaluate the existing model map at a different input fingerprint; drift is still reported")
    parser.add_argument("--json", action="store_true", help="emit the complete deterministic per-pair report")
    args = parser.parse_args(argv)
    try:
        report = analyze(args.python_sdk, args.blood_sdk)
    except (OSError, SyntaxError, UnicodeError, AuditError) as err:
        print(f"Cannot audit: {err}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"Reference: {PIN}")
        print("Upstream inputs:", "PIN MATCH" if report["pinned_inputs_match"] else "CHANGED",
              report["actual_input_sha256"])
        for kind, group in report["totals"].items():
            print(f"{kind}: {group['pairs']} pairs, {group['python_fields']} Python wire fields, "
                  f"{group['blood_fields']} Blood members, {group['path_fields']} verified URL arguments")
        for row in report["pairs"]:
            if row["missing"] or row["extra"]:
                print(f"{row['blood']} vs {row['upstream']}: missing={row['missing']!r}, extra={row['extra']!r}")
        print("Mapped fields:", "MATCH" if report["all_mapped_fields_match"] else "DIFFERENCES")
        print("Scope:", report["limits"])
    return 0 if (report["all_mapped_fields_match"] and (report["pinned_inputs_match"] or args.allow_upstream_change)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
