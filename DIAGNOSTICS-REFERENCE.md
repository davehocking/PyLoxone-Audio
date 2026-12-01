# Audio diagnostic reference

The audio support ZIP is generated locally by the authenticated host adapter. It includes bounded event/request summaries and build identities, not credentials or a full Home Assistant configuration. Downloading it does not upload it anywhere. See [collection and sharing](DIAGNOSTICS.md).

The exporter uses export-local aliases and omits direct household identifiers. Timestamps, activity patterns and aliases still provide privacy minimisation, not guaranteed anonymity. Inspect the actual ZIP before sharing and supply only the necessary failure window.

Collection state and retained-data availability are separate: stopped collection can still have records, while an empty export is not evidence that an operation succeeded. A send attempt, socket completion, device reply and observed physical effect are different observations.

Stock Home Assistant integration diagnostics are a separate export surface. Do not assume the audio ZIP's field policy applies to an unrelated log or Home Assistant diagnostic download.
