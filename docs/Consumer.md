# Consuming openai-blood

Blood references public symbols through their namespaces, not file imports. The
package name and exported namespace are both `openai`. The following
was exercised using a separate consumer package in a local workspace with
Blood 0.0.21 on Linux.

Start with the SDK checkout in a directory called `sdk` next to the
consumer directory:

```text
Workspace/
  workspace.blood
  sdk/
    package.blood
    src/
  consumer/
    package.blood
    Consumer.blood
```

Use this workspace manifest (the grants below are the Blood HTTP package's
transitive capability requirements):

```blood
Workspace {
    members: ["sdk", "consumer"]
    toolchain: "0.0.21"
    grants: [
        Grant { via: ["http", "schedule"], caps: [.Clock] },
        Grant { via: ["http", "tls"], caps: [.Fs] },
        Grant { via: ["http", "tls.io"], caps: [.Fs, .Net] },
    ]
}
```

In `consumer/package.blood`:

```blood
Package {
    name: "consumer"
    deps: [
        Dep {
            name: "openai",
            source: .Path { path: "../sdk" },
            caps: [.Clock, .Fs, .Net, .Process, .Random, .Scheduler],
        },
    ]
}
```

A consumer test in `consumer/Consumer.blood` can use the SDK's public
offline codec functions without a live HTTP connection:

```blood
namespace consumer

test "ExternalPackageCallsOpenai" {
    let request = openai.ResponseRequest { model: "example-model", input: "Hello" }
    let body = openai.EncodeResponseRequest(request)?
    assert body.contains(r#""model":"example-model""#)
    let reply = openai.DecodeResponse(r#"{"id":"resp_mock","object":"response","model":"example-model","output":[]}"#)?
    assert reply.id == "resp_mock"
}
```

Run from the workspace root:

```sh
blood pkg lock
blood test -k ExternalPackageCallsOpenai
```

For the mocked HTTP effect and a typed request to the Responses endpoint, see
[Responses.md](Responses.md). This prototype is not suitable for production or
real credentials while Blood's TLS implementation remains unaudited. This example uses a local checkout; use a verified development tag for a pinned version. No registry package is published.

## Repeatable public consumer regression gate

The committed `tools/VerifyPublicConsumer.py` creates a separate SDK/consumer
workspace from exact local source and verified locked dependencies, copies 82
published public-oriented regression cases (configuration, retry, provider,
workload, paging, schema, and typed HTTP tasks), and adds four public-only
fixtures for foreground response routing, trusted socket lifecycle, sealed
send ownership and explicit subject sources, then adds six public-only v0.25
fixtures for provider selection, scoped regional WebSocket routing, explicit
static Bedrock, recovery receipt, Translation lifecycle and deferred audio.
Adds four independent v0.26 public fixtures for administrator provider projection,
explicit hosted timing, platform metadata and owned Chat accepted-body timeout.
Adds four independent v0.27 public fixtures for checked Agent nullable replay,
explicit budget observation, safe metadata trace, and done-only verified
foreground Decisions. Adds eight independent v0.28 consumer fixtures for
explicit Agent output/partial observation/tool, workload issuer origin,
explicit WSS redirect, Assistant observer, runner preflight and decimal timeout metadata. Adds eight independent v0.29 public fixtures for pure URI templates, usage query, token continuation, file processing, nullable Agent session projection, shared delta merge, actual trusted provider socket and explicit registered Agent creation. Adds six independent v0.30 public fixtures for rich progress, per-Agent message text, Decision checked wire, typed Chat and Responses routing, and Conversation cursor. Adds six independent v0.31 public fixtures for terminal escaped Safety percent, vault display redaction, owned projected SSE, synthetic PCM, explicit encoded offer headers and typed runner text parts. Adds three independent v0.32 public fixtures for visible sparse stream snapshots, bounded provider-completed read history replay, and typed beta compaction progress. All 131 executed freshly with
Blood 0.0.21 native Linux, in bounded exact disjoint shards.

```sh
python -B tools/VerifyPublicConsumer.py --sdk . --workspace /tmp/IndependentBloodConsumer --report-dir /tmp/BloodConsumerReports --chunk 8
```

This is independent public package compilation and mock/pure native execution,
not live provider inference or a replacement for the full native SDK suite.
