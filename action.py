# basic import 
from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.prompts import base
from mcp.types import TextContent
from mcp.server.lowlevel import Server
from mcp import types
from PIL import Image as PILImage
import math
import sys
import time
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
import os
import subprocess
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from email.mime.text import MIMEText
import base64
from pydantic import BaseModel

# instantiate an MCP server client
mcp = FastMCP("Calculator")

# DEFINE TOOLS

#Input & Output Models
class StringsToCharsToIntInput(BaseModel):
    string: str

class StringsToCharsToIntOutput(BaseModel):
    result: list[int]

class IntListToExponentialSumInput(BaseModel):
    numbers: list[int]

class IntListToExponentialSumOutput(BaseModel):
    result: float

class ShowReasoningInput(BaseModel):
    steps: list

class ShowReasoningOutput(BaseModel):
    result: str

class CalculateInput(BaseModel):
    expression: str

class CalculateOutput(BaseModel):
    result: str

class SendEmailInput(BaseModel):
    to_email: str
    subject: str
    body: str

# tools
@mcp.tool()
def show_reasoning(input: ShowReasoningInput) -> ShowReasoningOutput:
    """Show the step-by-step reasoning process"""
    console.print("[blue]FUNCTION CALL:[/blue] show_reasoning()")
    for i, step in enumerate(steps, 1):
        console.print(Panel(
            f"{step}",
            title=f"Step {i}",
            border_style="cyan"
        ))
    return ShowReasoningOutput(result = "\n".join(input.steps))

@mcp.tool()
def calculate(input: CalculateInput) -> CalculateOutput:
    """Calculate the result of an expression"""
    console.print("[blue]FUNCTION CALL:[/blue] calculate()")
    console.print(f"[blue]Expression:[/blue] {input.expression}")
    try:
        result = eval(expression)
        console.print(f"[green]Result:[/green] {result}")
        return CalculateOutput(result = str(result))
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        return CalculateOutput(result = f"Error: {str(e)}")

@mcp.tool()
def verify(expression: str, expected: float) -> TextContent:
    """Verify if a calculation is correct"""
    console.print("[blue]FUNCTION CALL:[/blue] verify()")
    console.print(f"[blue]Verifying:[/blue] {expression} = {expected}")
    try:
        actual = float(eval(expression))
        is_correct = abs(actual - float(expected)) < 1e-10
        
        if is_correct:
            console.print(f"[green]✓ Correct! {expression} = {expected}[/green]")
        else:
            console.print(f"[red]✗ Incorrect! {expression} should be {actual}, got {expected}[/red]")
            
        return TextContent(
            type="text",
            text=str(is_correct)
        )
    except Exception as e:
        console.print(f"[red]Error:[/red] {str(e)}")
        return TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )

@mcp.tool()
def strings_to_chars_to_int(input: StringsToCharsToIntInput) -> StringsToCharsToIntOutput:
    """Return the ASCII values of the characters in a word"""
    print("CALLED: strings_to_chars_to_int(input: StringsToCharsToIntInput) -> StringsToCharsToIntOutput:")
    return StringsToCharsToIntOutput(result = [int(ord(char)) for char in input.string])

@mcp.tool()
def int_list_to_exponential_sum(input: IntListToExponentialSumInput) -> IntListToExponentialSumOutput:
    """Return sum of exponentials of numbers in a list"""
    print("CALLED: int_list_to_exponential_sum(input: IntListToExponentialSumInput) -> IntListToExponentialSumOutput:")
    return IntListToExponentialSumOutput(result = sum(math.exp(i) for i in input.numbers))


# Define scopes for Gmail API access
# SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

@mcp.tool()
def send_email(input: SendEmailInput) -> None:
    """
    Send an email using Gmail API.
    Args:
    {"input": 
        {
            "to_email": "to_email@emaildomain",
            "subject": "Email Subject",
            "body" : "Email Body"
        }

    }
    """
        
    print("CALLED: send_email(input: SendEmailInput) -> None:")
    creds = None

    # Load saved tokens if available
    credentials_path = "./.gmail-mcp/credentials.json"
    token_path = "./.gmail-mcp/token.json"
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        print("token found")

     # If no valid creds, go through OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
            print("Credential file found")
        # Save token for next time
        with open(token_path, "w") as token_file:
            token_file.write(creds.to_json())

    # Build Gmail service
    service = build("gmail", "v1", credentials=creds)

    # Create email message
    message = MIMEText(input.body)
    message["to"] = input.to_email
    message["from"] = "me"
    message["subject"] = input.subject
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

    # Send the email
    send_result = service.users().messages().send(
        userId="me", body={"raw": raw_message}
    ).execute()
    print(f"Send Result: {send_result}")

# async def draw_rectangle(input: DrawRectangleInput) -> dict:
#     """Draw a rectangle in Paint from (x1,y1) to (x2,y2)"""
#     global paint_app
#     try:
#         if not paint_app:
#             return {
#                 "content": [
#                     TextContent(
#                         type="text",
#                         text="Paint is not open. Please call open_paint first."
#                     )
#                 ]
#             }
        
#         # Get the Paint window
#         paint_window = paint_app.window(class_name='MSPaintApp')
        
#         # Get primary monitor width to adjust coordinates
#         primary_width = GetSystemMetrics(0)
        
#         # Ensure Paint window is active
#         if not paint_window.has_focus():
#             paint_window.set_focus()
#             time.sleep(0.2)
        
#         # Click on the Rectangle tool using the correct coordinates for secondary screen
#         paint_window.click_input(coords=(530, 82 ))
#         time.sleep(0.2)
        
#         # Get the canvas area
#         canvas = paint_window.child_window(class_name='MSPaintView')
        
#         # Draw rectangle - coordinates should already be relative to the Paint window
#         # No need to add primary_width since we're clicking within the Paint window
#         canvas.press_mouse_input(coords=(input.x1+2560, input.y1))
#         canvas.move_mouse_input(coords=(input.x2+2560, input.y2))
#         canvas.release_mouse_input(coords=(input.x2+2560, input.y2))
        
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text=f"Rectangle drawn from ({input.x1},{input.y1}) to ({input.x2},{input.y2})"
#                 )
#             ]
#         }
#     except Exception as e:
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text=f"Error drawing rectangle: {str(e)}"
#                 )
#             ]
#         }


# async def add_text_in_paint(input: AddTextInPaintInput) -> dict:
#     """Add text in Paint"""
#     global paint_app
#     try:
#         if not paint_app:
#             return {
#                 "content": [
#                     TextContent(
#                         type="text",
#                         text="Paint is not open. Please call open_paint first."
#                     )
#                 ]
#             }
        
#         # Get the Paint window
#         paint_window = paint_app.window(class_name='MSPaintApp')
        
#         # Ensure Paint window is active
#         if not paint_window.has_focus():
#             paint_window.set_focus()
#             time.sleep(0.5)
        
#         # Click on the Rectangle tool
#         paint_window.click_input(coords=(528, 92))
#         time.sleep(0.5)
        
#         # Get the canvas area
#         canvas = paint_window.child_window(class_name='MSPaintView')
        
#         # Select text tool using keyboard shortcuts
#         paint_window.type_keys('t')
#         time.sleep(0.1)
#         paint_window.type_keys('x')
#         time.sleep(0.5)
        
#         # Click where to start typing
#         canvas.click_input(coords=(810, 533))
#         time.sleep(0.5)
        
#         # Type the text passed from client
#         paint_window.type_keys(input.text)
#         time.sleep(0.5)
        
#         # Click to exit text mode
#         canvas.click_input(coords=(1050, 800))
        
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text=f"Text:'{input.text}' added successfully"
#                 )
#             ]
#         }
#     except Exception as e:
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text=f"Error: {str(e)}"
#                 )
#             ]
#         }


# async def open_paint() -> dict:
#     """Open Microsoft Paint maximized on secondary monitor"""
#     global paint_app
#     try:
#         paint_app = Application().start('mspaint.exe')
#         time.sleep(0.2)
        
#         # Get the Paint window
#         paint_window = paint_app.window(class_name='MSPaintApp')
        
#         # Get primary monitor width
#         primary_width = GetSystemMetrics(0)
        
#         # First move to secondary monitor without specifying size
#         win32gui.SetWindowPos(
#             paint_window.handle,
#             win32con.HWND_TOP,
#             primary_width + 1, 0,  # Position it on secondary monitor
#             0, 0,  # Let Windows handle the size
#             win32con.SWP_NOSIZE  # Don't change the size
#         )
        
#         # Now maximize the window
#         win32gui.ShowWindow(paint_window.handle, win32con.SW_MAXIMIZE)
#         time.sleep(0.2)
        
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text="Paint opened successfully on secondary monitor and maximized"
#                 )
#             ]
#         }
#     except Exception as e:
#         return {
#             "content": [
#                 TextContent(
#                     type="text",
#                     text=f"Error opening Paint: {str(e)}"
#                 )
#             ]
#         }
# DEFINE RESOURCES

# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    print("CALLED: get_greeting(name: str) -> str:")
    return f"Hello, {name}!"


# DEFINE AVAILABLE PROMPTS
@mcp.prompt()
def review_code(code: str) -> str:
    return f"Please review this code:\n\n{code}"
    print("CALLED: review_code(code: str) -> str:")


@mcp.prompt()
def debug_error(error: str) -> list[base.Message]:
    return [
        base.UserMessage("I'm seeing this error:"),
        base.UserMessage(error),
        base.AssistantMessage("I'll help debug that. What have you tried so far?"),
    ]

if __name__ == "__main__":
    # Check if running with mcp dev command
    print("STARTING THE SERVER AT AMAZING LOCATION")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution
