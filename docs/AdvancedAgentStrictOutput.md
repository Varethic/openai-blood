# Strict structured output for managed Agents

`WithStrictAgentOutputSchema(request, schema, limits)` is the explicit
Blood counterpart to the hosted Agent helper's Pydantic-derived output schema
normalization. Provide a JSON Schema value; it runs the [shared pinned strict
schema normalizer](ResponseStrictSchema.md), then attaches the normalized
format while preserving the rest of the session creation request. It refuses
an existing non-null output format instead of silently replacing it.

```blood
let configured = WithStrictAgentOutputSchema(request, callerSchema)?
let stream = AgentManagedStream.Create(config, configured, creationKey)?
defer stream.Close()
let outcome = stream.Drain()?
if outcome == .Completed {
    let answer = stream.FinalResult()?.Parse<MyOutput>()?
}
```

The helper does not reflect a Blood type, execute handlers, or mutate the
original schema. It enforces the shared normalizer's limits and inherits its
documented support and restrictions; the provider remains the authority on
accepted schema keywords and runtime output. Use
`WithAgentOutputSchema` for a schema already prepared by the caller.
