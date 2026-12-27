# Wattson
Project Wattson
A human-gated team of AI Agents for power system integration of loads and sources. 
Grid integration of loads and sources into a grid is often assumed to be as simple as connecting a plug and turning on the switch. While, we wish it was that simple; complex loads like electric vehicles, data centers and complex sources like PV and WES often have to go through a multi step process before getting integrated into the grid. 
(The entire project has been coded by hand (NO GEN AI has been used for writing code directly, while help has been taken), Hence mistakes can appear in the code. Feel free to contribute).

While the approach is quite straightforward, the question is - Can AI work together as a full stack team to deploy grid elements while ensuring that the power grid remains stable. 

This is where Wattson comes. Project wattson is a study of multiple AI Agents that takes a connection request and produces a traceable interconnection study: A validated grid model, the applicable grid-code limits, a set of solver runs, a verdict on each limits, proposed mitigations and a draft report. 
Following are the core roles of the AI Agents
1) Orchestrate - Turns a request into a study plan for feasible grid integration. EAch plan is validated in code before anything runs.
2) Data Intake - Parses nameplate data, inverter/turbine models, single-line diagrams, timeseries data.
3) Network modelling - Build or update the grid model, add new elements, and check topology
4) Standard and Grid-code agents - Retrieves the applicable clauses and tunrs them into a compliance checklist with numerical limits
5) Scenario  - Check operating conditions, Contingencies and varying profiles
6) Studies - Performing different studies on the solver.
7) Mitigation - Proposes fixes
8) Judge - Checks results if they are valid to the given network
9) Report - Drafts the interconnection study report.
10) Learning and Memory - Records lessons from completed studies and measured outcomes, and proposes new rules. 

Update - 2: Dec 25th 2026
The current architecture follows the below flowchart. Electrical engineering agent actions have not been defined in this image. 
The electrical engineering agent can access the python workspace autonomously, write code for the prompt given and report results. 
<img width="2646" height="3296" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/ed7c34a6-ff06-49f5-b0ad-8e0d14e0dd62" />
Updates yet to make - 
Add parallelism for AI Agent orchestration.
Add error handling. 
Add asynchronity.
Add RAG memory. 
Add external tools using MCP.
