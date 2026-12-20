# Column-level lineage for `raw.orders -> stg_orders -> fct_revenue`

Goal: answer "what breaks if `raw.orders.amount_cents` is renamed" from lineage data instead of by grepping SQL.

## 1. Capture design

Column lineage is not inferred by Marquez. It only appears if the producer puts a
`columnLineage` facet on the **output** dataset of each run. So the design has two parts:
who emits, and how the facet is computed.

**Identity conventions (one source, shared by emitter and query):**

| Object | Format | Value in this pipeline |
| --- | --- | --- |
| Dataset namespace | `<engine>://<host>:<port>` | `postgres://warehouse.internal:5432` |
| Dataset name | `<database>.<schema>.<table>` | `analytics.raw.orders`, `analytics.staging.stg_orders`, `analytics.marts.fct_revenue` |
| Job namespace | `dbt://<project>` | `dbt://analytics` |
| Job name | `<database>.<schema>.<model>` | `analytics.staging.stg_orders` |

Namespace and name are fixed per table for the life of the pipeline. If a table is renamed,
the dataset changes; if only a column is renamed, the dataset stays and the field node name
changes. That is exactly the change the impact query below is built around.

**Emitters (one per model run, after the SQL executes successfully):**

- `stg_orders`: emits one `COMPLETE` RunEvent with `inputs=[analytics.raw.orders]`,
  `outputs=[analytics.staging.stg_orders]` and, on that output, both the `schema` facet
  (final column names and types) and the `columnLineage` facet.
- `fct_revenue`: same shape, `inputs=[analytics.staging.stg_orders]`,
  `outputs=[analytics.marts.fct_revenue]`.

**How the facet is computed** (pick one, do not hand-write per model):

1. If the models run through dbt, use the OpenLineage dbt integration (`openlineage-dbt`):
   it derives `columnLineage` from the model SQL and column resolution. Nothing custom.
2. Otherwise, a small emitter parse the model SQL with `sqlglot` (its lineage/qualify
   output gives output column -> source columns plus the join/filter/sort dependencies),
   and maps the result onto `inputFields[].transformations`. The emitter is the only place
   that knows how SQL maps to facet values.

Both paths must set `DIRECT`/`INDIRECT` and the subtype honestly (see section 3), because the
impact query treats an `INDIRECT FILTER` dependency as "this column affects the whole output"
while a `DIRECT` dependency names the exact output column.

**Why the facet sits on the output dataset:** the facet describes how each *output* column
was produced from *input* columns, so it belongs to the producing run's output. Marquez stores
it and serves it back as the field-level graph in section 5.

## 2. Event schema (envelope)

The facet is an OpenLineage dataset facet. Do not invent a new schema; use the published ones:

- RunEvent envelope: `https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent`
- Column lineage facet: `https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet`
- Schema facet: `https://openlineage.io/spec/facets/1-1-1/SchemaDatasetFacet.json`

Required envelope fields for a `COMPLETE` event:

| Field | Type | Meaning |
| --- | --- | --- |
| `eventType` | `START` \| `RUNNING` \| `COMPLETE` \| `FAIL` \| `ABORT` | Send `COMPLETE` after the table is written; the facet is only stored on the final event. |
| `eventTime` | ISO-8601 UTC string | Time the run finished. |
| `producer` | URI | Emitter name and version, e.g. `https://github.com/acme/lineage-emitter/1.4.0`. |
| `schemaURL` | URI | RunEvent schema URL above. |
| `run.runId` | UUID | One id per model execution; links `START` and `COMPLETE` of the same run. |
| `job.namespace`, `job.name` | string | Job identity from section 1. |
| `inputs[]` | `{namespace, name}` | Upstream datasets read by the model. |
| `outputs[]` | `{namespace, name, facets}` | Written dataset(s); the lineage facets go here. |

`columnLineage` facet shape (1-2-0):

| Field | Type | Meaning |
| --- | --- | --- |
| `_producer`, `_schemaURL` | URI | Standard facet metadata; `_schemaURL` is the facet URL above. |
| `fields` | object, **required** | Key = output column name. Value: `inputFields` (list, required) of `{namespace, name, field, transformations[]}`. |
| `fields.*.inputFields[].transformations[]` | array | Each item `{type, subtype, description, masking}`. `type`: `DIRECT` (value derived from the input) or `INDIRECT` (value only *affected* by it). `subtype` for DIRECT: `IDENTITY`, `TRANSFORMATION`, `AGGREGATION`; for INDIRECT: `JOIN`, `GROUP_BY`, `FILTER`, `SORT`, `WINDOW`, `CONDITIONAL`. |
| `dataset` | array of `InputField` | Column dependencies that act on the whole output dataset (filters, joins, sorts, group-bys), not on one output column. |

`transformationType` and `transformationDescription` on the field entry still exist in 1-2-0 but are
marked deprecated; use `transformations[]` on each `inputField`.

## 3. Example event: `stg_orders`

Assuming the model is:

```sql
select order_id, customer_id, status, amount_cents,
       amount_cents / 100.0 as amount_usd,
       cast(created_at as date) as order_date
from analytics.raw.orders
where status = 'completed'
```

```json
{
  "eventType": "COMPLETE",
  "eventTime": "2026-12-19T03:12:44.512Z",
  "producer": "https://github.com/acme/lineage-emitter/1.4.0",
  "schemaURL": "https://openlineage.io/spec/2-0-2/OpenLineage.json#/$defs/RunEvent",
  "run": { "runId": "8f0c2f0e-3a5d-4d6e-9a51-2c0b7e4c1a77" },
  "job": {
    "namespace": "dbt://analytics",
    "name": "analytics.staging.stg_orders"
  },
  "inputs": [
    { "namespace": "postgres://warehouse.internal:5432", "name": "analytics.raw.orders" }
  ],
  "outputs": [
    {
      "namespace": "postgres://warehouse.internal:5432",
      "name": "analytics.staging.stg_orders",
      "facets": {
        "schema": {
          "_producer": "https://github.com/acme/lineage-emitter/1.4.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-1-1/SchemaDatasetFacet.json",
          "fields": [
            { "name": "order_id", "type": "BIGINT" },
            { "name": "customer_id", "type": "BIGINT" },
            { "name": "status", "type": "VARCHAR" },
            { "name": "amount_cents", "type": "BIGINT" },
            { "name": "amount_usd", "type": "DOUBLE" },
            { "name": "order_date", "type": "DATE" }
          ]
        },
        "columnLineage": {
          "_producer": "https://github.com/acme/lineage-emitter/1.4.0",
          "_schemaURL": "https://openlineage.io/spec/facets/1-2-0/ColumnLineageDatasetFacet.json#/$defs/ColumnLineageDatasetFacet",
          "fields": {
            "order_id": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "order_id",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY", "description": "", "masking": false }
                  ]
                }
              ]
            },
            "customer_id": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "customer_id",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY", "description": "", "masking": false }
                  ]
                }
              ]
            },
            "status": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "status",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY", "description": "", "masking": false }
                  ]
                }
              ]
            },
            "amount_cents": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "amount_cents",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "IDENTITY", "description": "", "masking": false }
                  ]
                }
              ]
            },
            "amount_usd": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "amount_cents",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "TRANSFORMATION", "description": "amount_cents / 100.0", "masking": false }
                  ]
                }
              ]
            },
            "order_date": {
              "inputFields": [
                {
                  "namespace": "postgres://warehouse.internal:5432",
                  "name": "analytics.raw.orders",
                  "field": "created_at",
                  "transformations": [
                    { "type": "DIRECT", "subtype": "TRANSFORMATION", "description": "CAST(created_at AS DATE)", "masking": false }
                  ]
                }
              ]
            }
          },
          "dataset": [
            {
              "namespace": "postgres://warehouse.internal:5432",
              "name": "analytics.raw.orders",
              "field": "status",
              "transformations": [
                { "type": "INDIRECT", "subtype": "FILTER", "description": "WHERE status = 'completed'", "masking": false }
              ]
            }
          ]
        }
      }
    }
  ]
}
```

The matching `fct_revenue` event has `inputs=[analytics.staging.stg_orders]` and, for
`revenue_usd`, a `DIRECT`/`AGGREGATION` input on `stg_orders.amount_usd` (plus a `GROUP_BY`
entry on `order_date` and `currency` in `dataset`). That second hop is what makes the
`amount_cents` rename reach `fct_revenue`.

## 4. Impact query: renaming `raw.orders.amount_cents`

Marquez exposes the column graph at `GET /api/v1/column-lineage` with
`nodeId`, `depth` (default 20) and `withDownstream` (default false). Node id formats:
`dataset:<ns>:<name>`, `datasetField:<ns>:<name>:<field>`, `job:<ns>:<name>`.

```bash
MARQUEZ=http://localhost:5000
BASE="$MARQUEZ/api/v1/column-lineage"
NS="postgres://warehouse.internal:5432"   # URL-encode when passed as one param

curl -sG "$BASE" \
  --data-urlencode "nodeId=datasetField:$NS:analytics.raw.orders:amount_cents" \
  --data-urlencode "depth=10" \
  --data-urlencode "withDownstream=true"
```

The graph nodes are `DATASET` and `JOB` only (Marquez openapi, `LineageGraph`). Downstream
columns that read the field show up on the downstream `DATASET` nodes' `columnLineage`
facet. Filter them:

```bash
curl -sG "$BASE" \
  --data-urlencode "nodeId=datasetField:$NS:analytics.raw.orders:amount_cents" \
  --data-urlencode "depth=10" \
  --data-urlencode "withDownstream=true" \
| jq -r '
  .graph[]
  | select(.type == "DATASET")
  | .data as $d
  | ($d.facets.columnLineage.fields // {}) | to_entries[]
  | select(any(.value.inputFields[]?;
               .namespace == "postgres://warehouse.internal:5432"
               and .name == "analytics.raw.orders"
               and .field == "amount_cents"))
  | "\($d.namespace) \($d.name) \(.key)  <- \(.value.inputFields[0].transformations[0].subtype)"'
```

Expected result for the pipeline above:

```
postgres://warehouse.internal:5432 analytics.staging.stg_orders amount_cents  <- IDENTITY
postgres://warehouse.internal:5432 analytics.staging.stg_orders amount_usd    <- TRANSFORMATION
postgres://warehouse.internal:5432 analytics.marts.fct_revenue revenue_usd     <- AGGREGATION
```

Read it as: the rename breaks both `stg_orders.amount_cents` (pass-through) and
`stg_orders.amount_usd` (arithmetic), and through `amount_usd` it breaks
`fct_revenue.revenue_usd`. Anything listed is a model that must be edited in the same change
or aliased (`amount_cents as amount_cents_x`); anything not listed is unaffected downstream.

To widen the check to any column used on the whole dataset (filters, joins, group-bys), also
run the same call with `nodeId=dataset:$NS:analytics.raw.orders` and read the `dataset`
array of each downstream model's facet for the field.

**Operational rule:** the query is only as current as the last `COMPLETE` event. Run it after
the producer of the changed model re-emits, or before the rename against the last deployed
run; a model whose emitter never sent a `columnLineage` facet is invisible here and must be
treated as affected until it emits.

## 5. Limits

- Marquez column lineage is column-name based. A rename that keeps the value but changes the
  name is a new field node; there is no automatic link from the old field to the new one. The
  query answers "what depended on the old name", which is the set to update.
- `INDIRECT` dependencies do not name an output column; they appear in `dataset`. The field
  query alone will miss a column that is only used in a `WHERE`, `JOIN` or `GROUP BY`; the
  dataset-level call above covers that case.
- The jq filter assumes the graph's `DATASET` node carries `facets.columnLineage` as in the
  Marquez `Dataset` schema; check one real response before relying on the exact path.
