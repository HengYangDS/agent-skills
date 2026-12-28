<!-- archify-pr-pack:start -->
<!-- archify-pr-meta: {"v":1,"baseSha":"041fe2127dbcefd2d8221151af08aea941409f2f","headSha":"aea9a285261dadec46c45205d84846cfe033ced0","assets":{}} -->
## Async billing: charge moved from handle() to a queue worker

main charged synchronously inside api.handle(): handle() called billing.charge(order), which called gateway.charge(order.total). The feature branch makes api.handle() publish request.order to a "charge" queue and return {"status": "accepted"} immediately; a new worker.consume(message) calls gateway.charge(message.order.total). src/billing.py is unchanged but api.handle() no longer calls it.

<code>filesChanged: 2</code> · <code>filesAdded: 1</code> · <code>additions: 6</code> · <code>deletions: 1</code>

Diff: <code>main...feature/async-billing</code> · <code>041fe21</code> → <code>aea9a28</code> (three-dot, merge-base)

From a synchronous charge inside handle() to a queue worker.

<a href="{{archify:asset:walkthrough-light}}"><picture><source media="(prefers-color-scheme: dark)" srcset="{{archify:asset:walkthrough-dark}}"><img alt="Async billing walkthrough (animated walkthrough)" src="{{archify:asset:walkthrough-light}}"></picture></a>

<a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deL2"><code>1. Before: charge runs inside handle() (src/api.py:2)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR4"><code>2. API publishes the charge job (src/api.py:4)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-f01583f61ba4ba5bb1f84661cdd8383cdd38f3d160fa63f7265aab54a1b1764dR2"><code>3. Worker consumes and charges (src/worker.py:2)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR4"><code>4. api.py: sync call out, reply changed (src/api.py:4)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR4"><code>5. Request path after the change (src/api.py:4)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR4"><code>6. New hop: api → queue → worker → gateway (src/api.py:4)</code> ↗</a> · <a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR5"><code>7. Response contract (src/api.py:5)</code> ↗</a>

### Service topology — charge call behind the queue

api no longer calls billing; it publishes to the added charge queue, which feeds the added worker. Billing and gateway remain in place.

<a href="{{archify:asset:topology-light}}"><picture><source media="(prefers-color-scheme: dark)" srcset="{{archify:asset:topology-dark}}"><img alt="Service topology — charge call behind the queue (architecture diagram)" src="{{archify:asset:topology-light}}"></picture></a>

### Charge sequence — before and after

The synchronous api -> billing -> gateway chain (removed) is replaced by api -> queue -> worker -> gateway (added); the reply to the caller changes from the charge result to {"status": "accepted"}.

<a href="{{archify:asset:flow-light}}"><picture><source media="(prefers-color-scheme: dark)" srcset="{{archify:asset:flow-dark}}"><img alt="Charge sequence — before and after (sequence diagram)" src="{{archify:asset:flow-light}}"></picture></a>

### Changes (5)

<table>
<thead><tr><th>Subject</th><th>Kind</th><th>Change</th><th>Detail</th><th>View</th></tr></thead>
<tbody><tr><td style="white-space: nowrap"><code>api.handle()</code><br><a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR4"><code>src/api.py:4</code> ↗</a></td><td style="white-space: nowrap">function</td><td style="white-space: nowrap">~ modified</td><td>publishes request.order to the &quot;charge&quot; queue and returns {&quot;status&quot;: &quot;accepted&quot;}</td><td style="white-space: nowrap"><code>flow</code></td></tr><tr><td style="white-space: nowrap"><code>billing.charge() call</code><br><a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deL2"><code>src/api.py:2</code> ↗</a></td><td style="white-space: nowrap">call</td><td style="white-space: nowrap">− removed</td><td>api.handle() no longer calls billing.charge(request.order)</td><td style="white-space: nowrap"><code>topology</code></td></tr><tr><td style="white-space: nowrap"><code>worker.consume()</code><br><a href="{{archify:pr-url}}/files#diff-f01583f61ba4ba5bb1f84661cdd8383cdd38f3d160fa63f7265aab54a1b1764dR2"><code>src/worker.py:2</code> ↗</a></td><td style="white-space: nowrap">function</td><td style="white-space: nowrap">+ added</td><td>new module calls gateway.charge(message.order.total)</td><td style="white-space: nowrap"><code>topology</code></td></tr><tr><td style="white-space: nowrap"><code>handle() response</code><br><a href="{{archify:pr-url}}/files#diff-d1f0f72ecbf1b8b4722b31c67c986a63dfaf0614dcf4ee3c77022ba76b38b3deR5"><code>src/api.py:5</code> ↗</a></td><td style="white-space: nowrap">contract</td><td style="white-space: nowrap">~ modified</td><td>returns {&quot;status&quot;: &quot;accepted&quot;} instead of the charge result</td><td style="white-space: nowrap"><code>flow</code></td></tr><tr><td style="white-space: nowrap"><code>src/billing.py</code></td><td style="white-space: nowrap">module</td><td style="white-space: nowrap">· unchanged</td><td>charge(order) stays in the tree, but api.handle() no longer calls it</td><td style="white-space: nowrap"><code>topology</code></td></tr></tbody>
</table>

<sub>Diagrams generated by Archify from change-marked JSON; removed items stay in place as ghosts. Counts are objective evidence, not a review verdict.</sub>
<!-- archify-pr-pack:end -->
