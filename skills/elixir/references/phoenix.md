# Phoenix and LiveView

## Scope every operation

- Follow the installed generators and router. On Phoenix 1.8, pass the authenticated scope into context operations, e.g. `Inventory.reserve(scope, item_id, quantity)`. Derive tenant and actor from trusted server state, never from form fields. Scope reads, writes, preloads and PubSub topics.
- Keep controllers and LiveViews thin. Translate request parameters and domain outcomes into responses, forms, redirects and flash messages. Let the context enforce authorization for every caller. Use verified `~p` routes where available.
- In LiveView, check the session on mount, resource access when parameters change and permissions for each event. Navigation within a `live_session` may skip the HTTP plug pipeline. Hidden controls are not access control. Recheck mutable permissions before sensitive writes.

## Keep per-socket work small

- `mount/3` can run for the initial HTTP request and again for the connected view. Gate subscriptions and timers with `connected?(socket)`. Don't perform irreversible work on mount. Rebuild state from the authoritative source on reconnect.
- Pass only needed values into async work. Bind `id = socket.assigns.item.id` **outside** the closure, then use `assign_async(socket, :item, fn -> {:ok, %{item: Inventory.get_item!(scope, id)}} end)`. Handle loading, empty and failed states. Use `start_async/3` and `handle_async/3` when completion needs explicit coordination. Reject stale results after navigation.
- For a changing collection, consider `stream/3` with a stable container ID, `phx-update="stream"` and the supplied DOM IDs on direct children. Bound the initial query and subsequent inserts; streaming alone doesn't bound the browser DOM. Reset when the underlying filter changes.

## Render and test

- Prefer HEEx function components. Declare `attr` and `slot` contracts; use a stateful LiveComponent only for independent event handling and state. Pass explicit assigns so change tracking can skip unrelated renders. Keep queries out of templates.
- Use `to_form/2` and stable form and control IDs. Validate input for feedback, then recast and authorize on submit. Preserve escaped output; don't mark user content as raw HTML.
- Drive `Phoenix.LiveViewTest` through forms, links and events. Assert rendered behavior and persisted effects. Include a forged cross-scope ID, direct navigation, denied mutation and reconnect where relevant.

[Phoenix scopes](https://hexdocs.pm/phoenix/scopes.html) · [LiveView security](https://hexdocs.pm/phoenix_live_view/security-model.html) · [Async work](https://hexdocs.pm/phoenix_live_view/Phoenix.LiveView.html) · [Components](https://hexdocs.pm/phoenix_live_view/Phoenix.Component.html)
