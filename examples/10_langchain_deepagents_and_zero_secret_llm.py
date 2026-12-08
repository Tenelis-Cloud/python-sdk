"""10 — LangChain, LangGraph & DeepAgents with Zero-Secret Broker LLM Injection.

Demonstrates:
  1. Connecting directly to OpenAI / Anthropic via LangChain `init_chat_model` (`tenelis_chat_model`)
  2. Running a DeepAgents / LangGraph agent (`tenelis_deep_agent`) backed by a Tenelis Firecracker VM
  3. Calling LLMs from INSIDE a Firecracker VM with `.with_llm_provider(...)` so API keys never enter the VM

Prerequisites:
    pip install 'tenelis[langchain]'
    export TENELIS_API_KEY="tnl_..."
    export OPENAI_API_KEY="sk-..."
    export ANTHROPIC_API_KEY="sk-ant-..."
    python3 examples/10_langchain_deepagents_and_zero_secret_llm.py
"""

import os

from tenelis import Tenelis, tenelis_chat_model, tenelis_deep_agent


def main() -> None:
    openai_key = os.environ.get("OPENAI_API_KEY", "")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not openai_key or not anthropic_key:
        raise SystemExit("Set OPENAI_API_KEY and ANTHROPIC_API_KEY to run this example.")

    # 1. Direct LangChain model calls (zero custom provider code to maintain)
    gpt = tenelis_chat_model("openai:gpt-6.2-sol", max_tokens=64)
    print("OpenAI gpt-6.2-sol:", gpt.invoke("Reply with ONLY: GPT62_READY").content)

    claude = tenelis_chat_model("anthropic:claude-opus-5-5", max_tokens=64)
    print("Anthropic claude-opus-5-5:", claude.invoke("Reply with ONLY: OPUS55_READY").content)

    # 2. DeepAgents / LangGraph agent executing commands inside a live Tenelis Firecracker VM
    agent, backend = tenelis_deep_agent(
        "anthropic:claude-opus-5-5",
        system_prompt="You are a concise engineering assistant. Use the sandbox tools to verify answers.",
        template="agent-4g",
        timeout=180,
    )
    try:
        result = agent.invoke({
            "messages": [{"role": "user", "content": "Run `uname -a && python3 --version` in the sandbox and summarize."}]
        })
        last_msg = result["messages"][-1]
        print("DeepAgent response:", getattr(last_msg, "content", last_msg))
    finally:
        backend.close()

    # 3. Zero-Secret Broker Injection: run code INSIDE the VM without real keys ever entering the VM
    client = Tenelis()
    with (
        client.sandbox("agent-4g")
        .timeout(180)
        .with_llm_provider("openai", openai_key)
        .with_llm_provider("anthropic", anthropic_key)
        .start()
    ) as sbx:
        # Confirm real keys are NOT in VM env
        env_out = sbx.run("env", check=True).stdout
        assert openai_key not in env_out and anthropic_key not in env_out

        # Placeholder key in the VM works transparently; the OpenBao broker injects the real header on egress
        code = (
            "python3 -c '"
            "import json, os, urllib.request; "
            "req = urllib.request.Request(\"https://api.openai.com/v1/chat/completions\", "
            "data=json.dumps({\"model\":\"gpt-6.2-sol\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hi in 3 words\"}],\"max_completion_tokens\":32}).encode(), "
            "headers={\"Content-Type\":\"application/json\",\"Authorization\":\"Bearer \" + os.environ[\"OPENAI_API_KEY\"]}); "
            "print(json.loads(urllib.request.urlopen(req, timeout=30).read())[\"choices\"][0][\"message\"][\"content\"])'"
        )
        print("Inside-VM zero-secret OpenAI call:", sbx.run(code, check=True).stdout.strip())


if __name__ == "__main__":
    main()
