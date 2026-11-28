# Sources

These are the sources behind the design choices described in the README.
Ystack has not measured how much its own review, companion, or writing workflows improve results.

## Kamoi et al. 2024

Ryo Kamoi, Yusen Zhang, Nan Zhang, Jiawei Han, and Rui Zhang. 2024. “When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs.” [arXiv:2406.01297](https://arxiv.org/abs/2406.01297).

The survey found that self-correction worked well on tasks with reliable external feedback and had little support when a prompted model supplied the feedback itself. This is why `repro` and `receipts` ask for evidence from a test or command.

## Huang et al. 2023

Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu, Xinying Song, and Denny Zhou. 2023. “Large Language Models Cannot Self-Correct Reasoning Yet.” [arXiv:2310.01798](https://arxiv.org/abs/2310.01798).

On the reasoning tasks studied, asking models to correct themselves without external feedback was unreliable and sometimes made their answers worse. This is one reason `council` brings in a separate reviewer.

## Panickssery et al. 2024

Arjun Panickssery, Samuel R. Bowman, and Shi Feng. 2024. “LLM Evaluators Recognize and Favor Their Own Generations.” [arXiv:2404.13076](https://arxiv.org/abs/2404.13076).

The models studied could sometimes recognize their own writing, and stronger recognition was linked to greater preference for that writing. This is why `council` uses reviewers that didn't write the work.

## Liu et al. 2023

Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, and Percy Liang. 2023. “Lost in the Middle: How Language Models Use Long Contexts.” [arXiv:2307.03172](https://arxiv.org/abs/2307.03172).

On question answering and retrieval tasks, models often did worse when relevant information sat in the middle of a long input. This is why `companion` keeps current decisions in a short board that each thread can reread.

## Chroma 2025

Kelly Hong, Anton Troynikov, and Jeff Huber. July 14, 2025. “Context Rot: How Increasing Input Tokens Impacts LLM Performance.” [Chroma Technical Report](https://www.trychroma.com/research/context-rot).

The report found that increasing input length could hurt performance even on simple tasks. This supports keeping the current board short while retaining older entries in the timeline.

## Anthropic skill authoring

Anthropic. “Skill authoring best practices.” Claude Platform Docs. [Set appropriate degrees of freedom](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices#set-appropriate-degrees-of-freedom).

The guide recommends more specific instructions when a step is fragile and more latitude when several approaches can work. This is why Ystack prescribes fragile steps and leaves choices such as what to test to the agent.

## Anthropic agent design

Erik S. and Barry Zhang. December 19, 2024. “Building effective agents.” Anthropic. [Article](https://www.anthropic.com/research/building-effective-agents).

The article distinguishes workflows that follow predefined code paths from agents that choose their own steps. This supports using scripts for repeatable operations and instructions for decisions that need judgment.

## StoryScope

Jenna Russell, Rishanth Rajendhran, Chau Minh Pham, Mohit Iyyer, and John Wieting. 2026. “StoryScope: Investigating idiosyncrasies in AI fiction.” [arXiv:2604.03136](https://arxiv.org/abs/2604.03136).

A classifier using narrative structure reached 93.2% macro-F1 at distinguishing human and model fiction in the study's corpus. This is why the voice guide in `write` looks at how a draft is organized as well as at its phrasing.

## Grice 1975

H. P. Grice. 1975. “Logic and Conversation.” In Peter Cole and Jerry L. Morgan (eds.), *Syntax and Semantics*, vol. 3, *Speech Acts*, pp. 41–58. [Chapter](https://web.stanford.edu/class/psych205/papers/Grice-1975.pdf).

Grice explains how people infer meaning beyond what a speaker explicitly says. This is why the reader-inference guide in `write` checks what a reader would infer from wording, emphasis, and omissions.

## Roberts 2012

Craige Roberts. 2012. “Information structure in discourse: Towards an integrated formal theory of pragmatics.” *Semantics & Pragmatics* 5, article 6, pp. 1–69. [Paper](https://www.asc.ohio-state.edu/roberts.21/LSA/Roberts.InfoStr.2012.pdf).

Roberts proposes that the question under discussion shapes what counts as relevant. This is why the reader-inference guide first asks what question the reader came to the passage with.
