# Conversations

This resource targets the REST operations listed in the pinned
[Conversations API method reference](https://github.com/openai/openai-python/blob/3e432ed070623e8b2ea7e131d06b297ca0d36b73/src/openai/resources/conversations/api.md).
All methods use an injected `http.Client`, as other SDK resources do.

| Operation | Blood function |
| --- | --- |
| Create | `CreateConversation(config, ConversationCreateParams)` |
| Retrieve | `RetrieveConversation(config, conversationId)` |
| Update | `UpdateConversation(config, conversationId, ConversationUpdateParams)` |
| Delete | `DeleteConversation(config, conversationId)` |
| Create items | `CreateConversationItems(config, conversationId, ConversationItemCreateParams, include)` |
| Retrieve item | `RetrieveConversationItem(config, conversationId, itemId, include)` |
| List items | `ListConversationItems(config, conversationId, ResponseItemListParams)` |
| Delete item | `DeleteConversationItem(config, conversationId, itemId)` |

`Conversation` and `ConversationDeleted` are typed response objects.
Create parameters are optional initial items, metadata, and a safety
identifier. Update requires metadata (an object or explicit null);
the HTTP method is POST for the update operation. Item deletion
returns the containing conversation, not a fabricated deleted-item
model.

Conversational item variants are represented as `std.json.Value`,
including image, file, reasoning and tool payloads. This preserves
fields which the SDK does not model separately. `DecodeConversationItemHeader`
extracts common identifier, item type, optional role and status.
Item creation accepts 1–20 objects. Query `include` values are separate
from the JSON body. Listing uses `ResponseItemList`, with raw per-item
data and cursor information; callers request subsequent pages using the
last ID when `hasMore` is true.

```blood
let items = [std.json.decode<std.json.Value>(r#"{"type":"message","role":"user","content":[{"type":"input_text","text":"Hello"}]}"#)?]
let conversation = openai.CreateConversation(config, openai.ConversationCreateParams { items: .Some(items) })?
let page = openai.ListConversationItems(config, conversation.id, openai.ResponseItemListParams { limit: .Some(20) })?
```

The SDK verifies endpoint behavior with deterministic offline fixtures in
[ConversationTests.blood](../tests/ConversationTests.blood).
It does not yet expose a distinct static type for every generated Python
item class, automatic cursor traversal, or live compatibility evidence.
