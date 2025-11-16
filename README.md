# Safe, Untrusted, Proof-Carrying AI Agents: towards the agentic lakehouse

## Overview

This repo contains the code to reproduce the prototype presented in our paper ["Safe, Untrusted, Proof-Carrying AI Agents: towards the agentic lakehouse"](https://arxiv.org/pdf/2510.09567), presented at [S2AI@IEEE Big Data 2025](https://conferences.cis.um.edu.mo/ieeebigdata2025/); in particular, we leverage [Bauplan](https://arxiv.org/pdf/2410.17465) as a programmable lakehouse (together with its MCP server) to showcase how an LLM-based agent can autonomously repair a data pipeline in a cloud lakehouse (and do it safely and under human supervision).

If you're curious about the final result before diving into the code, you can check out this [short video](https://www.loom.com/share/fc79b52601074a5ba06e2f0272be3c62) for a walkthrough of the prototype.

## Setup

### Bauplan API key

To use Bauplan, you need a free API key from the [website](https://www.bauplanlabs.com/). Once you have your key, follow the instructions to create a local configuration file.

### Python environment

We use `uv` to manage the Python environment: do 

```bash
uv sync
```

to create the environment and install the dependencies for this project.

### Environment variables

Create a `.env` file inside of the `src` folder by copying the `local.env` file and filling in the relevant API keys depending on the inference provider of choice.

### MCP server

Get the MCP server from [GitHub](https://github.com/BauplanLabs/bauplan-mcp-server) and follow the instructions to set it up. Start the MCP server with:

```bash
uv run python main.py --transport streamable-http --profile claudeagent
```

NOTE: we use `claude` as the model for this example and `claudeagent` as the corresponding Bauplan profile: make sure to change the relevant startup parameters in `launch_agent.py` (and possibly `model_utils.py`) if you wish to run with OpenAI or TogetherAI as inference provider. 

## Run the "self-repairing pipeline" loop

### Run the agent

When launching the main agentic loop, the script will first run a faulty pipeline (the code is in `bpln_pipeline`) to create a failed job, and then it will run the agent prompting it to repair (generically) recent failed jobs (the exact request to the agent is in `queries.py`) - since we have just ran a pipeline, we know that the request can be fullfilled. Of course, you can check the [Bauplan dashboard](https://app.bauplanlabs.com/jobs) to check that indeed the run was attempted and failed.

```bash
cd src
uv run python launch_agent.py
```

### Run the tests

We provide scenario-based tests to make sure the agent is calling the expected MCP-provided tools for certain predefined queries. To run the tests, make sure the MCP server is running (see above) and then run:

```bash
cd src
uv run pytest -vvv
```

NOTE: tests are currently only set up for the `claudeagent` profile.

## License

The code is released "as is" under the MIT License. See the LICENSE file for details.
