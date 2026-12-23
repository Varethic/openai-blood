# Data and job resources

This slice implements the 46 HTTP-bound operation methods for Batches, Fine-tuning, Evals, and Vector stores in the [pinned OpenAI Python API index](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/api.md). The paths below are relative to an SDK base URL that already includes `/v1`. The methods do real transport work through the caller-provided `http.Client`; tests inject an offline stub.

## Using the API

```blood
let created = openai.CreateBatch(config, openai.CreateBatchRequest {
    completionWindow: "24h",
    endpoint: "/v1/responses",
    inputFileId: "file-example",
})?
let next = openai.ListBatches(config, openai.ListBatchesQuery {
    after: .Some(created.id),
    limit: .Some(10),
})?
```

Supply path identifiers as plain strings, not pre-escaped text. The SDK escapes each ID and query value independently. Wire field names retain upstream snake case; Blood members use camel case. Known nested bodies and responses are typed. Open-ended mixtures, including eval grader criteria and vector-store filters, are `std.json.Value`. This preserves provider-defined fields without passing raw JSON fragments over the wire. String enums remain open strings, not exhaustive Blood enums. No declaration of full Python SDK parity is implied.

For optional request properties, outer `.None` omits the field. If upstream also permits explicit null, supply `.Some(.None)` for null or `.Some(.Some(value))` to send a value. Required nullable fields, such as vector-store file update attributes, serialize `.None` as null. Responses and query options do not require this nested construction.

Cursor-list methods return one typed `DataPage<T>` containing `data` and optional cursor metadata. Pass the cursor in a new query for another page. Evals, fine-tuning and batch pagination honor their own accepted filters. The checkpoint-permission operations use the supplied credentials; the provider requires suitable administrative permissions. The vector-store operations supply the compatibility header used by this upstream revision: `OpenAI-Beta: assistants=v2`.

## Batches

| Blood function | HTTP operation | Return |
| --- | --- | --- |
| `CreateBatch` | `POST /batches` | `Batch` |
| `GetBatch` | `GET /batches/{batch_id}` | `Batch` |
| `ListBatches` | `GET /batches` | `DataPage<Batch>` |
| `CancelBatch` | `POST /batches/{batch_id}/cancel` | `Batch` |

## Fine-tuning

| Blood function | HTTP operation | Return |
| --- | --- | --- |
| `CreateFineTuningJob` | `POST /fine_tuning/jobs` | `FineTuningJob` |
| `GetFineTuningJob` | `GET /fine_tuning/jobs/{fine_tuning_job_id}` | `FineTuningJob` |
| `ListFineTuningJobs` | `GET /fine_tuning/jobs` | `DataPage<FineTuningJob>` |
| `CancelFineTuningJob` | `POST /fine_tuning/jobs/{fine_tuning_job_id}/cancel` | `FineTuningJob` |
| `ListFineTuningJobEvents` | `GET /fine_tuning/jobs/{fine_tuning_job_id}/events` | `DataPage<FineTuningJobEvent>` |
| `PauseFineTuningJob` | `POST /fine_tuning/jobs/{fine_tuning_job_id}/pause` | `FineTuningJob` |
| `ResumeFineTuningJob` | `POST /fine_tuning/jobs/{fine_tuning_job_id}/resume` | `FineTuningJob` |
| `ListFineTuningJobCheckpoints` | `GET /fine_tuning/jobs/{fine_tuning_job_id}/checkpoints` | `DataPage<FineTuningJobCheckpoint>` |
| `CreateCheckpointPermissions` | `POST /fine_tuning/checkpoints/{fine_tuned_model_checkpoint}/permissions` | `DataPage<CheckpointPermission>` |
| `GetCheckpointPermissions` | `GET /fine_tuning/checkpoints/{fine_tuned_model_checkpoint}/permissions` | `CheckpointPermissions` |
| `ListCheckpointPermissions` | `GET /fine_tuning/checkpoints/{fine_tuned_model_checkpoint}/permissions` | `DataPage<CheckpointPermission>` |
| `DeleteCheckpointPermission` | `DELETE /fine_tuning/checkpoints/{fine_tuned_model_checkpoint}/permissions/{permission_id}` | `DeletedCheckpointPermission` |
| `RunFineTuningGrader` | `POST /fine_tuning/alpha/graders/run` | `FineTuningGraderResult` |
| `ValidateFineTuningGrader` | `POST /fine_tuning/alpha/graders/validate` | `FineTuningGraderValidation` |

## Evals

| Blood function | HTTP operation | Return |
| --- | --- | --- |
| `CreateEval` | `POST /evals` | `Eval` |
| `GetEval` | `GET /evals/{eval_id}` | `Eval` |
| `UpdateEval` | `POST /evals/{eval_id}` | `Eval` |
| `ListEvals` | `GET /evals` | `DataPage<Eval>` |
| `DeleteEval` | `DELETE /evals/{eval_id}` | `DeletedEval` |
| `CreateEvalRun` | `POST /evals/{eval_id}/runs` | `EvalRun` |
| `GetEvalRun` | `GET /evals/{eval_id}/runs/{run_id}` | `EvalRun` |
| `ListEvalRuns` | `GET /evals/{eval_id}/runs` | `DataPage<EvalRun>` |
| `DeleteEvalRun` | `DELETE /evals/{eval_id}/runs/{run_id}` | `DeletedEvalRun` |
| `CancelEvalRun` | `POST /evals/{eval_id}/runs/{run_id}/cancel` | `EvalRun` |
| `GetEvalOutputItem` | `GET /evals/{eval_id}/runs/{run_id}/output_items/{output_item_id}` | `EvalOutputItem` |
| `ListEvalOutputItems` | `GET /evals/{eval_id}/runs/{run_id}/output_items` | `DataPage<EvalOutputItem>` |

## Vector stores

| Blood function | HTTP operation | Return |
| --- | --- | --- |
| `CreateVectorStore` | `POST /vector_stores` | `VectorStore` |
| `GetVectorStore` | `GET /vector_stores/{vector_store_id}` | `VectorStore` |
| `UpdateVectorStore` | `POST /vector_stores/{vector_store_id}` | `VectorStore` |
| `ListVectorStores` | `GET /vector_stores` | `DataPage<VectorStore>` |
| `DeleteVectorStore` | `DELETE /vector_stores/{vector_store_id}` | `VectorStoreDeleted` |
| `SearchVectorStore` | `POST /vector_stores/{vector_store_id}/search` | `DataPage<VectorStoreSearchHit>` |
| `CreateVectorStoreFile` | `POST /vector_stores/{vector_store_id}/files` | `VectorStoreFile` |
| `GetVectorStoreFile` | `GET /vector_stores/{vector_store_id}/files/{file_id}` | `VectorStoreFile` |
| `UpdateVectorStoreFile` | `POST /vector_stores/{vector_store_id}/files/{file_id}` | `VectorStoreFile` |
| `ListVectorStoreFiles` | `GET /vector_stores/{vector_store_id}/files` | `DataPage<VectorStoreFile>` |
| `DeleteVectorStoreFile` | `DELETE /vector_stores/{vector_store_id}/files/{file_id}` | `VectorStoreFileDeleted` |
| `GetVectorStoreFileContent` | `GET /vector_stores/{vector_store_id}/files/{file_id}/content` | `DataPage<VectorStoreFileContent>` |
| `CreateVectorStoreFileBatch` | `POST /vector_stores/{vector_store_id}/file_batches` | `VectorStoreFileBatch` |
| `GetVectorStoreFileBatch` | `GET /vector_stores/{vector_store_id}/file_batches/{batch_id}` | `VectorStoreFileBatch` |
| `CancelVectorStoreFileBatch` | `POST /vector_stores/{vector_store_id}/file_batches/{batch_id}/cancel` | `VectorStoreFileBatch` |
| `ListVectorStoreFileBatchFiles` | `GET /vector_stores/{vector_store_id}/file_batches/{batch_id}/files` | `DataPage<VectorStoreFile>` |

## Boundaries

These functions cover the documented wire operations, not all high-level Python conveniences. Resource-specific `extra_body`, arbitrary header overrides, async iterators, vector polling/bulk-upload orchestration and live-provider validation aren't certified by these operation tests. See the project compatibility and parity documentation for independently verified features.
