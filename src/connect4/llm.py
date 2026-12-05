import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

class ChatModel:
    def __init__(self, name):
        self.tokenizer = AutoTokenizer.from_pretrained(name, padding_side = "left")
        self.model = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.float16)
        self.model.to("cuda")

    def ask(self, prompts, max_new_tokens=96):
        texts =[]
        for prompt in prompts:
            messages = [{"role":"user", "content":prompt}]
            texts.append(self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True))
        inputs = self.tokenizer(texts, return_tensors="pt",padding=True).to("cuda")
        with torch.no_grad():
            output = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        new_tokens = output[:, inputs["input_ids"].shape[1]:]
        return self.tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
    