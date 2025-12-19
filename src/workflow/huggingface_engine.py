"""
Hugging Face Inference Client based workflow engine.
"""
from huggingface_hub import InferenceClient
import json
from langchain_core.messages import HumanMessage, AIMessage
from src.workflow.instructions import AGENT_DIRECTIVES

class HuggingFaceWorkflowEngine:
    def __init__(self, model_name, access_key, operations):
        self.client = InferenceClient(model=model_name, token=access_key)
        self.operations = {op.name: op for op in operations}
        self.model_name = model_name
        
    def _build_operation_schema(self):
        schemas = []
        for name, operation in self.operations.items():
            schema = operation.args_schema.model_json_schema()
            schemas.append({
                "name": name,
                "description": operation.description,
                "parameters": schema
            })
        return json.dumps(schemas, indent=2)

    def invoke(self, inputs):
        user_message = inputs.get("input")
        history = inputs.get("chat_history", [])
        
        # Normalize directives (remove double braces for non-LangChain usage)
        normalized_directives = AGENT_DIRECTIVES.replace("{{", "{").replace("}}", "}")
        
        messages = [{
            "role": "system", 
            "content": normalized_directives + f"\n\nAVAILABLE OPERATIONS:\n{self._build_operation_schema()}\n\nTo execute an operation, respond with JSON: {{\"tool\": \"operation_name\", \"args\": {{...}}}}"
        }]
        
        for msg in history:
            role = "user" if isinstance(msg, HumanMessage) else "assistant"
            messages.append({"role": role, "content": msg.content})
            
        messages.append({"role": "user", "content": user_message})

        # Execution loop (max 5 iterations)
        for iteration in range(5):
            try:
                response = self.client.chat_completion(
                    messages=messages,
                    max_tokens=512,
                    temperature=0.01
                )
                content = response.choices[0].message.content
                
                # Detect operation invocation
                print(f"[DEBUG] Model response: {content[:200]}...")
                if "{" in content and "tool" in content and "args" in content:
                    print(f"[DEBUG] Tool call detected!")
                    try:
                        start_idx = content.find("{")
                        end_idx = content.rfind("}") + 1
                        json_payload = content[start_idx:end_idx]
                        operation_call = json.loads(json_payload)
                        
                        op_name = operation_call.get("tool")
                        op_args = operation_call.get("args")
                        
                        print(f"[DEBUG] Tool: {op_name}, Args: {op_args}")
                        
                        if op_name in self.operations:
                            messages.append({"role": "assistant", "content": content})
                            print(f"Executing {op_name} with {op_args}")
                            outcome = self.operations[op_name].invoke(op_args)
                            
                            messages.append({"role": "user", "content": f"Operation Result: {outcome}. Please continue."})
                            continue
                        else:
                            print(f"[DEBUG] Tool '{op_name}' not found in operations: {list(self.operations.keys())}")
                    except Exception as parse_err:
                        print(f"[DEBUG] JSON parse error: {parse_err}")
                        pass
                
                return {"output": content}
                
            except Exception as e:
                print(f"[ERROR] Engine call failed. Messages: {json.dumps(messages, default=str)}")
                return {"output": f"Error: {e}"}
        
        return {"output": "Execution limit reached."}
