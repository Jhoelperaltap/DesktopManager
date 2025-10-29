"""
Remote Control Handler - Mouse, keyboard, and command execution
"""

import logging
import platform
import subprocess
from typing import Dict, Any, List, Optional
import pyautogui
from pynput import mouse, keyboard
import json

logger = logging.getLogger(__name__)

# Disable pyautogui failsafe for production
pyautogui.FAILSAFE = False

class RemoteControlHandler:
    """
    Handles remote control operations (mouse, keyboard, commands)
    """
    
    def __init__(self, 
                 whitelist: Optional[List[str]] = None,
                 blacklist: Optional[List[str]] = None,
                 require_confirmation: bool = True):
        self.whitelist = whitelist or []
        self.blacklist = blacklist or [
            "rm -rf", "del /f", "format", "shutdown", "reboot",
            "mkfs", "dd if=", ":(){ :|:& };:"  # Fork bomb
        ]
        self.require_confirmation = require_confirmation
        self.mouse_controller = mouse.Controller()
        self.keyboard_controller = keyboard.Controller()
        
    async def handle_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle remote control event
        """
        event_type = event.get("type")
        
        try:
            if event_type == "mouse_move":
                return await self.handle_mouse_move(event)
            elif event_type == "mouse_click":
                return await self.handle_mouse_click(event)
            elif event_type == "mouse_scroll":
                return await self.handle_mouse_scroll(event)
            elif event_type == "key_press":
                return await self.handle_key_press(event)
            elif event_type == "key_release":
                return await self.handle_key_release(event)
            elif event_type == "command":
                return await self.handle_command(event)
            else:
                return {"success": False, "error": f"Unknown event type: {event_type}"}
        except Exception as e:
            logger.error(f"Error handling event {event_type}: {e}")
            return {"success": False, "error": str(e)}
            
    async def handle_mouse_move(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle mouse move event"""
        x = event.get("x", 0)
        y = event.get("y", 0)
        
        try:
            pyautogui.moveTo(x, y)
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    async def handle_mouse_click(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle mouse click event"""
        button = event.get("button", "left")  # left, right, middle
        clicks = event.get("clicks", 1)
        x = event.get("x")
        y = event.get("y")
        
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, clicks=clicks, button=button)
            else:
                pyautogui.click(clicks=clicks, button=button)
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    async def handle_mouse_scroll(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle mouse scroll event"""
        delta_x = event.get("deltaX", 0)
        delta_y = event.get("deltaY", 0)
        
        try:
            if delta_y != 0:
                pyautogui.scroll(int(delta_y))
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    async def handle_key_press(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle key press event"""
        key = event.get("key")
        
        try:
            pyautogui.keyDown(key)
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    async def handle_key_release(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle key release event"""
        key = event.get("key")
        
        try:
            pyautogui.keyUp(key)
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    async def handle_command(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Handle command execution"""
        command = event.get("command", "")
        
        # Validate command
        if not self.validate_command(command):
            return {
                "success": False,
                "error": "Command not allowed or blacklisted"
            }
            
        # Check if confirmation is required
        if self.require_confirmation and not event.get("confirmed", False):
            return {
                "success": False,
                "error": "Command requires user confirmation",
                "requires_confirmation": True,
                "command": command
            }
            
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                "success": True,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Command timeout"}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    def validate_command(self, command: str) -> bool:
        """
        Validate if command is allowed
        """
        command_lower = command.lower()
        
        # Check blacklist
        for blocked in self.blacklist:
            if blocked.lower() in command_lower:
                logger.warning(f"Blocked command: {command}")
                return False
                
        # Check whitelist if configured
        if self.whitelist:
            for allowed in self.whitelist:
                if command_lower.startswith(allowed.lower()):
                    return True
            logger.warning(f"Command not in whitelist: {command}")
            return False
            
        return True
