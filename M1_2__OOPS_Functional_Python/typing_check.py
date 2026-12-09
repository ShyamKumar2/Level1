from typing import Literal
Role = Literal["system", "user", "assistant"]

def make_message(role: Role, content: str) -> dict[str, str]:
    return {"role": role, "content": content}

#uncomment below line and execute
#make_message("robot", 42) 
