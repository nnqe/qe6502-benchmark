## Explore the results

This benchmark compares integrated snapshots of 6502-family CPU cores using
functional ROMs, instruction-level test corpora and interrupt scenarios. Correct
final registers, correct cycle counts and correct per-cycle bus activity are
separate validation levels.

| Read | What you will find |
| --- | --- |
| [NMOS 6502 results](nmos.html) | Klaus throughput, legal/undocumented opcode coverage, instruction, timing and bus mismatches |
| [65C02 results](cmos.html) | WDC, Rockwell and Synertek/ST model-specific results |
| [IRQ/NMI interrupt results](interrupts.html) | Basic instruction-boundary tests and precision interrupt timing |
| [Test methodology](methodology.html) | Test sources, counting rules, supported levels and interpretation limits |
| [Raw result files](results.html) | Original TXT summaries and per-opcode TSV logs |
| [Full evaluation report](report.html) | All tables, per-core integration profiles, interpretation and rankings |

## What the tests answer

- **Smoke:** can the integrated core reset and execute basic operations?
- **Klaus:** does the functional ROM reach its success address, and at what measured throughput?
- **SingleStep:** do final CPU state, cycle counts and observable bus traces match the corpus?
- **Interrupts:** how does the integrated core handle IRQ/NMI assertions, interrupt arbitration and short pulse windows?

## Read comparisons with their limits

The published performance tables describe the checked-in Apple M5 / macOS /
AppleClang Release result set. They are not hardware-independent speed claims.
Instruction-stepped cores and cores with host-visible per-cycle bus APIs have
different integration costs and validation capabilities.

Headline SingleStep failures count **opcodes**, while TSV files also record
failed **individual cases**. An unsupported test level is not a failed result.
Adapter limitations and CPU-model differences can affect the comparison.

The benchmark was created during `qe6502` development. External test corpora and
netlist-style references are used where available; see the
[methodology](methodology.html) and [interrupt notes](adapter-notes.html) for the
contracts and caveats. The full report discloses its AI-generated authorship.

## Source code and provenance

[Browse the benchmark repository](https://github.com/nnqe/qe6502-benchmark),
[core adapters](https://github.com/nnqe/qe6502-benchmark/tree/main/toolbox),
[instruction tests](https://github.com/nnqe/qe6502-benchmark/tree/main/tests) and
[interrupt tests](https://github.com/nnqe/qe6502-benchmark/tree/main/interrupts).

The website is generated from the checked-in README, methodology and result
files. Publishing does not rerun tests. Use the source commit linked in the
footer when citing a particular website snapshot, together with the original
logs and any available run metadata.
