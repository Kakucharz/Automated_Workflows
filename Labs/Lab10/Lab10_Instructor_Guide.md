# Lab 10 | Scientific product studio

Show students one output from your Instantaneous State InSAR work and walk through what you would need to trust its next update. A single time series for one point or arc is enough. Show the previous estimate and what changed after a new observation, with the acquisition date, units, reference and one quality diagnostic. Keep the processing details to a short explanation of what comes in, what you calculate and what you publish.

If your current result isn’t ready, open the companion Amsterdam figure. The accompanying PDF shows two panels from Wang et al. (2026) and gives you three prompts. The paper’s solution updates with newly available SAR observations. For this class, frame the scientific product as relative line of sight position in mm and, optionally, instantaneous velocity in mm/year for a selected arc. Ask what could make a change ambiguous and what evidence an analyst would inspect. For regular QC, ask what date should appear when no eligible acquisition arrives. For QC on demand, ask what you would inspect at a selected epoch, such as a phase quality measure from amplitude dispersion or the time since the last observation. [Wang et al. (2026), Fig. 7](https://repository.tudelft.nl/file/File_ff5a634a-1db7-4562-8b6d-d677c65356ed?preview=1#page=10)

For a familiar example, open the Lab 09 native report at `Krakow/native/report/index.html`. Use the 0.00 and 0.15 MNDWI thresholds from the same real scene to ask why a quality report must show processing settings alongside result values. The input bundle and the native steps are in the course repository. [Lab 09](https://github.com/sholtkamp-AGH/Automated_Workflows/tree/main/Labs/Lab09)

## A 90 minute class

| Minutes | Activity | Evidence to look for |
| ---: | --- | --- |
| 0–10 | Explain the rest of the course. Show where a project result and its producing attempt already live. | Everyone knows the three graded checkpoints and can locate an existing run. |
| 10–25 | Present one Delft result and take two interpretations of the same visible change. Show the Lab 09 counterpart briefly. | You can point to the measured quantity, its reference and what is missing from each interpretation. |
| 25–45 | Have everyone scope an individual product and inspect one real input or completed run. | A real observation is available and the requested output fits one site and one scientific question. |
| 45–65 | Have each person sketch the output and write a QC rule with an action. Pair them for a five minute critique. | Each person can explain who would use the output and what would make them hold it back. |
| 65–85 | Let them write the product brief and begin a small result from data they already have. Walk around and settle scope. | Each brief names a real input, a calculation, an output and one meaningful quality measure. |
| 85–90 | Ask for a short progress check. | Each person knows what first result to bring to regular QC. |

For a project with an unfinished algorithm, start from a real existing result and choose a first calculation that uses it. Examples include a summary over an area, a difference between two eligible observations, or a transect through a completed interferogram. Ask for the output and a short explanation before expanding the science.

## What to give them at each checkpoint

Use the same result and run identifiers in the report, the on demand tool and the web page. The current workflow already tracks attempts, files and assessments in SQLite. The optical report also exposes JSON. For InSAR, a completed pair can be reassessed with a revised spatial reference, transect or quality threshold through the existing analysis config. [EO Processing README](https://github.com/sholtkamp-AGH/Automated_Workflows/blob/main/Labs/eo-processing/README.md) · [Data handoff guide](https://github.com/sholtkamp-AGH/Automated_Workflows/blob/main/Labs/eo-processing/docs/ML_HANDOFF.md)

| Stage | What you provide | Evidence for completion |
| --- | --- | --- |
| Regular QC | One automatic report for your reference project. Show how an assessment and a report follow a completed run or a configured cadence on a workstation. Reuse existing catalogue and reporting functions where possible. | It runs automatically and a saved report shows the observation date, report time, provenance and quality status. Include one operational check such as freshness or a failed run and one scientific check such as usable coverage or valid referenced coverage. Show a normal case and a flagged or missing case. A replay of stored acquisitions is enough to demonstrate the trigger. |
| QC on demand | A short CLI or local view that selects one acquisition, pair or attempt. Show the metric, its rule, the result and one plot, mask or log that explains the status. If the check changes a policy, keep the assessment separately identifiable. | A peer selects a case. The team can explain the result from saved evidence during the demo. Missing observations or diagnostics return a clear reason. |
| Web interface | A local page showing your result and its observation date, with a route to the regular QC summary and a selected result’s diagnostic detail. | A peer can find the latest result, its age, what it measures and why a result was flagged. The page reads the same QC evidence used in the previous stages. |

Use the completion evidence as the three grading checkpoints. Give informal feedback this week. Keep cadence and scientific thresholds specific to the project and ask for a brief justification. A missing observation should have its own status in the report. An older valid product can stay visible with its date and age.

## Optional alarms after regular QC

Once the routine report works, offer an optional email or SMS notification. Have each project pick one situation that calls for action and name the person who can act. An overdue acquisition can prompt the operator to check discovery and processing. A change that passes QC can prompt the analyst to review the observations. For the InSAR example, show how you would confirm a change across two acquisitions before asking the analyst to inspect the phase and nearby arcs. The filled product brief includes a trial rule.

Use the saved QC report to decide when to alert. Put the reason, acquisition date or expected time, requested action and a link or ID for the QC evidence in the message. Start by previewing the message locally. Replay a case that qualifies, a case that does not and a repeat of the same event. Keep one alert record per event so a report rerun does not send the message again. A saved preview is enough to demonstrate the extension at the open house.

## Open house

Give each project about five minutes to show the question, scientific product, regular QC and one investigation, followed by two minutes of peer questions. If time is tight, run the demos in parallel stations. Have each visitor choose a real run or a historical flagged case and ask what the system would show if the next expected observation were missing. Ask for one piece of evidence they could use and one change they would make to the workflow. Have each project keep a completed run and a flagged case available locally for the live demo.

## Ready to paste into the course announcement

This week we start the final project phase. Bring one real scene, pair or completed run from your project. In class you’ll choose a scientific question, sketch the result you want your workflow to produce and identify a quality check that would affect whether you trust it. This week is for feedback. The three graded checkpoints will cover regular QC, QC on demand and a local web interface. You can also add an optional email or SMS alert if your project can identify a case where someone needs to act. We’ll finish with an open house where you can try each other’s systems and ask how they handle questionable or missing observations.
