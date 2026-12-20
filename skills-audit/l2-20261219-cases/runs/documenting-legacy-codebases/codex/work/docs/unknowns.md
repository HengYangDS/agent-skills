# Open questions

The [scripts](../legacy/) establish local behavior. The [project note](../README.md) names a contact to consult before changes. It supplies no operating instructions or business rules.

| Question                                                          | Evidence checked                                                                                                                      | What would resolve it                                                                 |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Which unit does `amount` use, and how should the report round it? | The calculation scales values by 100. Neither the scripts nor the project note identify a currency or define a rounding policy.       | An approved example from the report owner, including fractional and negative amounts. |
| Should an incomplete batch produce a report?                      | The row handler skips errors. The [inventory](coverage.md#source-inventory) contains no tests or sample orders that establish intent. | Acceptance criteria for missing headers, rejected orders and non-finite values.       |
| Who supplies orders, launches the job and reads the result?       | Both entry points use local files. The supplied tree has no scheduler, deployment settings or downstream reader.                      | The deployed job definition and the input and output owners' file agreements.         |
| Which revision runs in production?                                | The [snapshot checks](coverage.md) found no Git history or release manifest.                                                          | A source revision matched to the deployed scripts and interpreter.                    |
