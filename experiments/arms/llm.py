"""`llm-A`, `llm-B`, `llm-C`: the prompted arm (T4.2; protocol 9.2 to 9.4, D-0044). Which model plays is the
run's configuration; this file is the same for all.

Each day is one call: the system message is the prompt file and the wrapper's rules text, the user message is
the whole rendered observation and the notes the model last wrote. Nothing else is sent. The runner gives the
arm config, the run's configuration with the prompt file's text in it, and call(messages, read), which makes
the logged call, has read(reply) parse a reply that came, and returns protocol 9.4's event ("ok", "refusal",
"transport" or "timeout"). The arm never sees the client, the run folder or a key (D-0242). Decisions: D-0244
(notes and counts), D-0249 (the prompt).
"""
from bisect import bisect_right

from storegym.text import RULES, count_tokens, fallback_action, parse_reply, render

NOTES_CAP = 2000  # protocol 9.3, as count_tokens counts
COUNTS = ("fallback_days_parse", "fallback_days_refusal", "fallback_days_timeout", "fallback_days_transport",
          "fallback_sku_fields", "notes_truncations", "order_qmax_setdowns")  # protocol 9.4


def parse(reply, obs, action_space):
    """The wrapper's parse_reply, with notes that a message and a log line can hold: a JSON escape can give half a
    surrogate pair, which UTF-8 cannot, and it becomes "?"."""
    action, report = parse_reply(reply, obs, action_space)
    report["notes"] = report["notes"].encode(errors="replace").decode()
    return action, report


def kept(notes):
    """The part of a reply's notes that the next message shows: the longest start within the cap (protocol 9.3)."""
    if count_tokens(notes) <= NOTES_CAP:
        return notes
    return notes[:bisect_right(range(len(notes)), NOTES_CAP, key=lambda n: count_tokens(notes[:n])) - 1]


def make(observation_space, action_space, seed, *, call, config):
    system = config["prompt_text"] + "\n" + RULES
    notes = ""

    def act(obs):
        nonlocal notes
        action, report = fallback_action(obs), None

        def read(reply):
            nonlocal action, report
            action, report = parse(reply, obs, action_space)
            return report

        event = call([{"role": "system", "content": system},
                      {"role": "user", "content": f"{render(obs, config['event_names'])}\nYour notes:\n{notes}"}], read)
        if event != "ok" or not report["parsed"]:  # a whole-day fallback; the notes last written stand
            act.counts[f"fallback_days_{'parse' if event == 'ok' else event}"] += 1
            return action
        # fields, not SKUs: a SKU with neither usable adds 2 (D-0244)
        act.counts["fallback_sku_fields"] += int(report["price_unusable"].sum() + report["order_unusable"].sum())
        act.counts["order_qmax_setdowns"] += int(report["order_set_down"].sum())
        notes = kept(report["notes"])
        act.counts["notes_truncations"] += notes != report["notes"]
        return action

    act.counts = dict.fromkeys(COUNTS, 0)
    return act
