"""Wrapper around a Hugging Face chat model."""
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

class ChatModel:
    """Chat model loaded with transformers, on GPU if available."""
    def __init__(self, name):
        """Load tokenizer and model."""
        self.tokenizer = AutoTokenizer.from_pretrained(name, padding_side = "left")
        if torch.cuda.is_available():
            self.device = "cuda"
            dtype = torch.float16
        else:
            self.device = "cpu"
            dtype = torch.float32
        self.model = AutoModelForCausalLM.from_pretrained(name, dtype=dtype)
        self.model.to(self.device)

    def ask(self, prompts, max_new_tokens=16):
        """Answer a batch of prompts with greedy decoding."""
        texts =[]
        for prompt in prompts:
            messages = [{"role":"user", "content":prompt}]
            # prefill: the reply starts with "ANSWER:", so the model only completes the answer
            texts.append(self.tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True)+"ANSWER:") 
        inputs = self.tokenizer(texts, return_tensors="pt",padding=True).to(self.device)
        with torch.no_grad():
            output = self.model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
        new_tokens = output[:, inputs["input_ids"].shape[1]:]
        answers = self.tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
        return ["ANSWER:" + a for a in answers]
    