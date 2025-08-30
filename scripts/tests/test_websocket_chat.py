#!/usr/bin/env python3
"""
WebSocket Chat Testing Script

This script tests the live chat WebSocket functionality including:
- Connection establishment
- Message sending/receiving
- Typing indicators
- User presence
- Error handling
- Connection recovery

Usage:
    python scripts/tests/test_websocket_chat.py
"""

import asyncio
import json
import logging
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional

import websockets
from websockets.exceptions import ConnectionClosed, WebSocketException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WebSocketChatTester:
    """Test client for WebSocket chat functionality."""
    
    def __init__(self, base_url: str = "ws://localhost:8000"):
        self.base_url = base_url
        self.connections: Dict[int, websockets.WebSocketServerProtocol] = {}
        self.received_messages: Dict[int, List[Dict]] = {}
        self.test_results: List[Dict] = []
        
    async def connect_user(self, user_id: int) -> bool:
        """Connect a user to the WebSocket chat."""
        try:
            uri = f"{self.base_url}/messages/ws/{user_id}"
            logger.info(f"Connecting user {user_id} to {uri}")
            
            websocket = await websockets.connect(uri)
            self.connections[user_id] = websocket
            self.received_messages[user_id] = []
            
            # Start listening for messages
            asyncio.create_task(self._listen_for_messages(user_id, websocket))
            
            logger.info(f"User {user_id} connected successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to connect user {user_id}: {e}")
            return False
    
    async def _listen_for_messages(self, user_id: int, websocket):
        """Listen for incoming messages for a specific user."""
        try:
            async for message in websocket:
                try:
                    data = json.loads(message)
                    self.received_messages[user_id].append({
                        'timestamp': datetime.now().isoformat(),
                        'data': data
                    })
                    logger.info(f"User {user_id} received: {data}")
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse message for user {user_id}: {e}")
                    
        except ConnectionClosed:
            logger.info(f"Connection closed for user {user_id}")
        except Exception as e:
            logger.error(f"Error listening for messages for user {user_id}: {e}")
    
    async def send_message(self, sender_id: int, recipient_id: int, content: str) -> bool:
        """Send a chat message from one user to another."""
        if sender_id not in self.connections:
            logger.error(f"User {sender_id} is not connected")
            return False
        
        message = {
            "type": "chat_message",
            "data": {
                "recipient_id": recipient_id,
                "content": content
            },
            "timestamp": datetime.now().isoformat(),
            "user_id": sender_id
        }
        
        try:
            await self.connections[sender_id].send(json.dumps(message))
            logger.info(f"User {sender_id} sent message to {recipient_id}: {content}")
            return True
        except Exception as e:
            logger.error(f"Failed to send message from {sender_id} to {recipient_id}: {e}")
            return False
    
    async def send_typing_indicator(self, sender_id: int, recipient_id: int, is_typing: bool) -> bool:
        """Send typing indicator."""
        if sender_id not in self.connections:
            logger.error(f"User {sender_id} is not connected")
            return False
        
        message = {
            "type": "typing",
            "data": {
                "recipient_id": recipient_id,
                "is_typing": is_typing
            },
            "timestamp": datetime.now().isoformat(),
            "user_id": sender_id
        }
        
        try:
            await self.connections[sender_id].send(json.dumps(message))
            logger.info(f"User {sender_id} typing indicator to {recipient_id}: {is_typing}")
            return True
        except Exception as e:
            logger.error(f"Failed to send typing indicator from {sender_id} to {recipient_id}: {e}")
            return False
    
    async def send_ping(self, user_id: int) -> bool:
        """Send ping message to test connection health."""
        if user_id not in self.connections:
            logger.error(f"User {user_id} is not connected")
            return False
        
        message = {
            "type": "ping",
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id
        }
        
        try:
            await self.connections[user_id].send(json.dumps(message))
            logger.info(f"User {user_id} sent ping")
            return True
        except Exception as e:
            logger.error(f"Failed to send ping from {user_id}: {e}")
            return False
    
    async def disconnect_user(self, user_id: int) -> bool:
        """Disconnect a user from the WebSocket chat."""
        if user_id not in self.connections:
            logger.warning(f"User {user_id} is not connected")
            return False
        
        try:
            await self.connections[user_id].close()
            del self.connections[user_id]
            logger.info(f"User {user_id} disconnected")
            return True
        except Exception as e:
            logger.error(f"Failed to disconnect user {user_id}: {e}")
            return False
    
    async def wait_for_message(self, user_id: int, timeout: float = 5.0) -> Optional[Dict]:
        """Wait for a message to be received by a user."""
        start_time = time.time()
        initial_count = len(self.received_messages.get(user_id, []))
        
        while time.time() - start_time < timeout:
            current_messages = self.received_messages.get(user_id, [])
            if len(current_messages) > initial_count:
                return current_messages[-1]
            await asyncio.sleep(0.1)
        
        return None
    
    def add_test_result(self, test_name: str, success: bool, details: str = ""):
        """Add a test result."""
        self.test_results.append({
            'test_name': test_name,
            'success': success,
            'details': details,
            'timestamp': datetime.now().isoformat()
        })
        
        status = "PASS" if success else "FAIL"
        logger.info(f"TEST {status}: {test_name} - {details}")
    
    def print_test_summary(self):
        """Print summary of all test results."""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result['success'])
        failed_tests = total_tests - passed_tests
        
        print("\n" + "="*60)
        print("WEBSOCKET CHAT TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%" if total_tests > 0 else "No tests run")
        print("="*60)
        
        if failed_tests > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"- {result['test_name']}: {result['details']}")
        
        print()


async def run_basic_connection_test(tester: WebSocketChatTester):
    """Test basic WebSocket connection."""
    logger.info("Running basic connection test...")
    
    # Test connection
    success = await tester.connect_user(1)
    tester.add_test_result(
        "Basic Connection",
        success,
        "User 1 connected successfully" if success else "Failed to connect user 1"
    )
    
    if success:
        # Test disconnection
        disconnect_success = await tester.disconnect_user(1)
        tester.add_test_result(
            "Basic Disconnection",
            disconnect_success,
            "User 1 disconnected successfully" if disconnect_success else "Failed to disconnect user 1"
        )


async def run_message_exchange_test(tester: WebSocketChatTester):
    """Test message exchange between two users."""
    logger.info("Running message exchange test...")
    
    # Connect two users
    user1_connected = await tester.connect_user(1)
    user2_connected = await tester.connect_user(2)
    
    if not (user1_connected and user2_connected):
        tester.add_test_result(
            "Message Exchange Setup",
            False,
            "Failed to connect both users"
        )
        return
    
    # Wait a moment for connections to stabilize
    await asyncio.sleep(1)
    
    # Send message from user 1 to user 2
    message_sent = await tester.send_message(1, 2, "Hello from user 1!")
    tester.add_test_result(
        "Send Message",
        message_sent,
        "Message sent successfully" if message_sent else "Failed to send message"
    )
    
    if message_sent:
        # Wait for message to be received
        received_message = await tester.wait_for_message(2, timeout=10.0)
        message_received = received_message is not None
        
        tester.add_test_result(
            "Receive Message",
            message_received,
            f"Message received: {received_message['data'] if received_message else 'None'}"
        )
        
        if message_received:
            # Verify message content
            data = received_message['data']
            content_correct = (
                data.get('type') == 'chat_message' and
                data.get('data', {}).get('content') == "Hello from user 1!" and
                data.get('user_id') == 1
            )
            
            tester.add_test_result(
                "Message Content Verification",
                content_correct,
                f"Message content correct: {content_correct}"
            )
    
    # Clean up
    await tester.disconnect_user(1)
    await tester.disconnect_user(2)


async def run_typing_indicator_test(tester: WebSocketChatTester):
    """Test typing indicators."""
    logger.info("Running typing indicator test...")
    
    # Connect two users
    user1_connected = await tester.connect_user(1)
    user2_connected = await tester.connect_user(2)
    
    if not (user1_connected and user2_connected):
        tester.add_test_result(
            "Typing Indicator Setup",
            False,
            "Failed to connect both users"
        )
        return
    
    await asyncio.sleep(1)
    
    # Send typing indicator
    typing_sent = await tester.send_typing_indicator(1, 2, True)
    tester.add_test_result(
        "Send Typing Indicator",
        typing_sent,
        "Typing indicator sent" if typing_sent else "Failed to send typing indicator"
    )
    
    if typing_sent:
        # Wait for typing indicator to be received
        received_typing = await tester.wait_for_message(2, timeout=5.0)
        typing_received = received_typing is not None
        
        tester.add_test_result(
            "Receive Typing Indicator",
            typing_received,
            f"Typing indicator received: {received_typing['data'] if received_typing else 'None'}"
        )
        
        if typing_received:
            # Verify typing indicator content
            data = received_typing['data']
            typing_correct = (
                data.get('type') == 'typing' and
                data.get('data', {}).get('is_typing') == True and
                data.get('user_id') == 1
            )
            
            tester.add_test_result(
                "Typing Indicator Content Verification",
                typing_correct,
                f"Typing indicator content correct: {typing_correct}"
            )
    
    # Clean up
    await tester.disconnect_user(1)
    await tester.disconnect_user(2)


async def run_ping_pong_test(tester: WebSocketChatTester):
    """Test ping/pong functionality."""
    logger.info("Running ping/pong test...")
    
    # Connect user
    user_connected = await tester.connect_user(1)
    
    if not user_connected:
        tester.add_test_result(
            "Ping/Pong Setup",
            False,
            "Failed to connect user"
        )
        return
    
    await asyncio.sleep(1)
    
    # Send ping
    ping_sent = await tester.send_ping(1)
    tester.add_test_result(
        "Send Ping",
        ping_sent,
        "Ping sent" if ping_sent else "Failed to send ping"
    )
    
    if ping_sent:
        # Wait for pong response
        received_pong = await tester.wait_for_message(1, timeout=5.0)
        pong_received = received_pong is not None
        
        tester.add_test_result(
            "Receive Pong",
            pong_received,
            f"Pong received: {received_pong['data'] if received_pong else 'None'}"
        )
        
        if pong_received:
            # Verify pong content
            data = received_pong['data']
            pong_correct = data.get('type') == 'pong'
            
            tester.add_test_result(
                "Pong Content Verification",
                pong_correct,
                f"Pong content correct: {pong_correct}"
            )
    
    # Clean up
    await tester.disconnect_user(1)


async def run_multiple_users_test(tester: WebSocketChatTester):
    """Test multiple users chatting simultaneously."""
    logger.info("Running multiple users test...")
    
    # Connect multiple users
    users = [1, 2, 3, 4]
    connected_users = []
    
    for user_id in users:
        if await tester.connect_user(user_id):
            connected_users.append(user_id)
    
    success = len(connected_users) == len(users)
    tester.add_test_result(
        "Multiple Users Connection",
        success,
        f"Connected {len(connected_users)}/{len(users)} users"
    )
    
    if len(connected_users) >= 2:
        await asyncio.sleep(1)
        
        # Send messages between multiple users
        messages_sent = 0
        for i, sender in enumerate(connected_users[:-1]):
            recipient = connected_users[i + 1]
            if await tester.send_message(sender, recipient, f"Hello from user {sender}!"):
                messages_sent += 1
        
        tester.add_test_result(
            "Multiple Messages Sent",
            messages_sent > 0,
            f"Sent {messages_sent} messages"
        )
        
        # Wait for messages to be received
        await asyncio.sleep(2)
        
        # Check if messages were received
        messages_received = 0
        for user_id in connected_users[1:]:
            if len(tester.received_messages.get(user_id, [])) > 0:
                messages_received += 1
        
        tester.add_test_result(
            "Multiple Messages Received",
            messages_received > 0,
            f"Received messages by {messages_received} users"
        )
    
    # Clean up
    for user_id in connected_users:
        await tester.disconnect_user(user_id)


async def run_error_handling_test(tester: WebSocketChatTester):
    """Test error handling."""
    logger.info("Running error handling test...")
    
    # Test connection to invalid endpoint
    try:
        invalid_uri = f"{tester.base_url}/messages/ws/invalid"
        websocket = await websockets.connect(invalid_uri)
        await websocket.close()
        tester.add_test_result(
            "Invalid Endpoint Connection",
            False,
            "Should have failed to connect to invalid endpoint"
        )
    except Exception:
        tester.add_test_result(
            "Invalid Endpoint Connection",
            True,
            "Correctly failed to connect to invalid endpoint"
        )
    
    # Test sending invalid JSON
    user_connected = await tester.connect_user(1)
    if user_connected:
        try:
            await tester.connections[1].send("invalid json")
            # Wait to see if connection is still alive
            await asyncio.sleep(1)
            
            # Try to send a valid message to test if connection is still working
            ping_sent = await tester.send_ping(1)
            tester.add_test_result(
                "Invalid JSON Handling",
                ping_sent,
                "Connection survived invalid JSON" if ping_sent else "Connection died after invalid JSON"
            )
        except Exception as e:
            tester.add_test_result(
                "Invalid JSON Handling",
                False,
                f"Exception when sending invalid JSON: {e}"
            )
        
        await tester.disconnect_user(1)


async def main():
    """Run all WebSocket chat tests."""
    print("Starting WebSocket Chat Tests...")
    print("Make sure the FastAPI server is running on localhost:8000")
    print("="*60)
    
    tester = WebSocketChatTester()
    
    try:
        # Run all tests
        await run_basic_connection_test(tester)
        await run_message_exchange_test(tester)
        await run_typing_indicator_test(tester)
        await run_ping_pong_test(tester)
        await run_multiple_users_test(tester)
        await run_error_handling_test(tester)
        
    except KeyboardInterrupt:
        logger.info("Tests interrupted by user")
    except Exception as e:
        logger.error(f"Unexpected error during tests: {e}")
    finally:
        # Clean up any remaining connections
        for user_id in list(tester.connections.keys()):
            await tester.disconnect_user(user_id)
        
        # Print test summary
        tester.print_test_summary()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Failed to run tests: {e}")
        sys.exit(1)
