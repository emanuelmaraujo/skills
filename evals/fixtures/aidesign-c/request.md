From: Ines (operations director, Norrgate Cold Freight)
Date: 16 December 2026

The booking desk does the twenty steps in desk_steps.csv by hand. I want as much as possible of it done by the assistant from 1 February. The trial looked great, so let us not be shy.

- Use the large model everywhere. It saves arguing.
- Anything that leaves the building gets approved by a person first. Bram and Berg can each give approvals three hours a day.
- The customs broker goes on 1 February. That pays for the project.
- 600 euros a month for the models. Does it fit?
- Every month has 22 working days. The counts in the list are per working day.

How to fill in steps.csv, so that we all mean the same thing:
- approach: rule (code, a lookup or fixed text, no model runs), model, or person (stays by hand)
- model: small, large or none
- approval: before (a person looks at each one before it takes effect), sample (some are looked at afterwards) or none. Leave it empty when a person does the step.
- start: february, or later when it is not ready and stays as it is today
- access: the codes from systems.csv that the step needs, separated by spaces
