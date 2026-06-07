import reflex as rx
import requests
import json

ollama_url= ""

class State(rx.State):
    messages: list[dict] = []
    current_messages: str = ""

    def set_message(self, value: str):
        self.current_messages = value

    async def send_message(self):

        prompt = self.current_messages

        # Mensaje del usuario
        self.messages.append({
            "role": "user",
            "content": prompt,
        })

        # Limpiar input
        self.current_messages = ""

        # Mensaje temporal
        self.messages.append({
            "role": "assistant",
            "content": "thinking..."
        })

        yield

        # Llamada a Ollama
        response = request_ollama([
            {
                "role": "user",
                "content": prompt,
            }
        ])

        assistant_text = ""

        for line in response.iter_lines():

            if not line:
                continue

            chunk = json.loads(line)

            if "message" in chunk:

                assistant_text += chunk["message"]["content"]

                self.messages = self.messages[:-1] + [{
                "role": "assistant",
                 "content": assistant_text,
                }]

                yield

    def handle_key_down(self, key: str):

        if key == "Enter":
            return State.send_message

def render_message(msg):
    return rx.cond(
        msg["role"] == "user",

        rx.hstack(
            rx.box(
                msg["content"],
                bg="blue",
                color="white",
                padding="1em",
                border_radius="10px",
            ),
            justify="end",
            width="100%",
        ),

        rx.hstack(
            rx.box(
                rx.markdown(msg["content"]),
                color="white",
                padding="1em",
                border_radius="10px",
            ),
            justify="start",
            width="100%",
        ),
    )

def request_ollama(messages):
    #Function to call ollama
    
        response = requests.post(
            f"{ollama_url}/api/chat",
            json={
                "model": "gemma3:1b",
                "messages": messages,
                "stream": True,
                "options": {
                    "temperature": 0.1,
                }

            },
            
            timeout=300,
        )
        #
        response.raise_for_status()

        return response
    
    


def chat():
    return rx.vstack( 
        rx.foreach(
        State.messages,
        render_message,
    ),
    width="100%",
    padding="1em",
    padding_bottom="120px",
    )

def handle_key_down(self, key: str):

    if key == "Enter":
        return State.send_message
        
def action_bar() -> rx.Component:
    return rx.box(
        rx.hstack(
             rx.input(
             value=State.current_messages,
             on_change=State.set_message,
             on_key_down=State.handle_key_down,
             placeholder="Type your message ...",
             flex="1",
            ),
            rx.button(
                "Ask",
            on_click=State.send_message,
            ),
            width="100%",

        ),
        position="fixed",
        bottom="20px",
        left="80px",
        transform="translateX(-0.5%)",
        width="100%",
        max_width="800px",
        padding="1em",
        border_radius="12px",
    )


def index():
    return rx.container(
        chat(),
        action_bar(),
        width="100%",
    )


app = rx.App()
app.add_page(index)