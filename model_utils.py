"""Load the Adaption-trained LoRA adapter on top of its base model and get answers.
The adapter was trained on Qwen3.5-2B, which is a 'ConditionalGeneration' model,
so we try a few loader classes until one works."""
import json, os, re
import torch
import transformers
from transformers import AutoTokenizer
from parse_utils import parse_completion

def pick_device():
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"

def load(model_path):
    device = pick_device()
    dtype = torch.float16 if device in ("cuda", "mps") else torch.bfloat16
    tok = AutoTokenizer.from_pretrained(model_path)
    cfg = json.load(open(os.path.join(model_path, "adapter_config.json")))
    base_name = cfg["base_model_name_or_path"]

    base, errors = None, []
    for cls_name in ["AutoModelForCausalLM", "AutoModelForImageTextToText", "Qwen3_5ForConditionalGeneration"]:
        cls = getattr(transformers, cls_name, None)
        if cls is None:
            continue
        for kw in ("dtype", "torch_dtype"):
            try:
                base = cls.from_pretrained(base_name, **{kw: dtype})
                break
            except Exception as e:
                errors.append(f"{cls_name}({kw}): {str(e)[:150]}")
        if base is not None:
            break
    if base is None:
        raise RuntimeError("Could not load base model " + base_name + "\n" + "\n".join(errors))

    from peft import PeftModel
    model = PeftModel.from_pretrained(base, model_path)
    try:
        model = model.merge_and_unload()
    except Exception:
        pass
    model.to(device).eval()
    print(f"Loaded {base_name} + adapter on {device}")
    return tok, model

def answer(tok, model, posting, email=""):
    """Same prompt shape as the training data: the posting, then 'Recruiter email: ...'."""
    user = posting.strip() + (f" Recruiter email: {email.strip()}" if email and email.strip() else "")
    msgs = [{"role": "user", "content": user}]
    try:
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
    except Exception:
        prompt = user
    device = next(model.parameters()).device
    ids = tok(prompt, return_tensors="pt").to(device)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=400, do_sample=False)
    text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    return parse_completion(text), text
