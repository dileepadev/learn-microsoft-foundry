# 8. Trace and evaluate

Last checked: 30 December 2026

After this module you can see what an agent did, score how well it did it, and know whether a change made it better.

- **Tracing** answers "what happened in this run?"
- **Evaluation** answers "how good is it over many runs?"

You need both. A trace explains one bad answer. An evaluation tells you whether bad answers are rare.

## Trace a run

A trace is a tree of steps, called *spans*: the agent run, each model call, each tool call. Every span has its time, its token use, and its errors.

### In Foundry

Connect an Application Insights resource to your project. After that, Foundry records traces for its agents without any code. Open your agent in the portal to see them.

- Traces take 2 to 5 minutes to appear.
- The portal shows the last 90 days.
- To read traces, people need the **Log Analytics Reader** role.
- Application Insights has its own cost.

### On your machine

You can print a trace to the terminal while you develop. This is client-side tracing, which is experimental:

```python
os.environ["AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING"] = "true"
azure_settings.tracing_implementation = "opentelemetry"

provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
AIProjectInstrumentor().instrument()
```

The second line is easy to miss. When this course tested `azure-ai-projects` 2.12.1, leaving it out gave no spans and no error.

Full sample: [tracing.py](../samples/python/tracing.py)

### Keep private data out

Client-side traces leave out prompts and answers unless you set `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=true`. Leave it off outside development.

The `@trace_function` decorator is different. It **always** records the values that go in and out of your function. Do not put it on functions that handle personal data.

## Evaluate

An evaluation runs a set of test questions through your agent and scores each answer.

### Choose what to measure

| Question | Evaluators |
| --- | --- |
| Is the answer clear and on topic? | Coherence, fluency, relevance |
| Is it supported by the sources? | Groundedness, retrieval |
| Did the agent do its job? | Task completion, task adherence, intent resolution |
| Did it use tools well? | Tool call accuracy, tool selection |
| Is it safe? | Violence, hate and unfairness, sexual, self-harm |
| Does it meet **our** rules? | A rubric evaluator you write |

Several of the agent evaluators are in preview.

Many evaluators use a second model as a judge. A judge can be wrong, so read some of its results yourself. The scores are most useful for comparing two versions, not as an exact grade.

A **rubric evaluator** scores against your own list, such as "gives the refund deadline" or "never promises a date". This is often the most useful one, because it measures what your users need.

### Run one

```python
evaluation = openai.evals.create(
    name="travel-guide quality",
    data_source_config=...,   # the shape of one test row
    testing_criteria=[...],   # the evaluators
)
run = openai.evals.runs.create(
    eval_id=evaluation.id,
    data_source=...,          # your questions and the agent to test
)
```

Then wait until the status is `completed`, and open `run.report_url`.

Full sample: [evaluate_agent.py](../samples/python/evaluate_agent.py)

The `openai` package may warn that the Evals API is deprecated. That notice is about OpenAI's own service. Foundry runs its evaluations at your project endpoint, and Microsoft Learn listed no retirement for them on 30 December 2026.

### Build a small test set

1. Start with 20 real questions. Include easy ones, hard ones, and ones the agent should refuse.
2. When a user reports a bad answer, add it.
3. Run the set before each new version goes live.
4. Change one thing at a time, or you will not know what helped.

## Common mistakes

- **Testing only with questions you know work.**
- **Trusting one average.** Read the worst five answers too.
- **Judging with the model you are testing, and nothing else.** Read a sample yourself, or use another judge.
- **Recording full prompts in production** without checking your privacy rules.

## Check yourself

1. One user got a strange answer. Do you start with a trace or an evaluation?
2. Version 4 scores 4.1 for coherence and version 3 scored 4.0. Is version 4 better?
3. Why should `@trace_function` not wrap a function that takes a customer's address?

<details>
<summary>Answers</summary>

1. A trace. It shows what happened in that run.
2. Not enough to say. The difference is small, so read the answers and check your own rubric.
3. It records the address in the trace every time.

</details>

## Read more

- [Agent tracing](https://learn.microsoft.com/azure/foundry/observability/concepts/trace-agent-concept)
- [Set up tracing](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-setup)
- [Client-side tracing](https://learn.microsoft.com/azure/foundry/observability/how-to/trace-agent-client-side)
- [Evaluate an agent](https://learn.microsoft.com/azure/foundry/observability/how-to/evaluate-agent)
- [Built-in evaluators](https://learn.microsoft.com/azure/foundry/concepts/built-in-evaluators)

---

Previous: [7. Ground answers in your data](07-knowledge.md) | Next: [9. Guardrails and security](09-guardrails-and-security.md)
