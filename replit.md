# Chinese Visa Application Telegram Bot

## Overview

This is a Telegram bot designed to collect and process Chinese visa applications. The bot guides users through a structured application process, collecting personal information, documents, and photos, then forwards completed applications to an administrator for review. The system uses a finite state machine to manage the multi-step application workflow and provides a user-friendly interface in Russian.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Framework
- **aiogram 3.x**: Modern async Telegram bot framework chosen for its robust FSM (Finite State Machine) support and clean API design
- **Async/await pattern**: Ensures non-blocking operations for handling multiple users simultaneously
- **Router-based architecture**: Modular handler organization for better code maintainability

### State Management
- **MemoryStorage FSM**: Uses aiogram's built-in finite state machine with memory storage for tracking user progress through the application process
- **State validation**: Each step includes input validation (date format, phone number format) before proceeding
- **Multi-step workflow**: Guides users through collecting personal data, documents, photos, and additional information

### Data Flow Architecture
- **Collection phase**: Bot collects user data through conversational interface
- **Validation layer**: Input validation for critical fields (dates, phone numbers)
- **Admin forwarding**: Completed applications are formatted and sent to designated admin chat
- **No persistent storage**: Current implementation uses memory-only storage, suitable for lightweight deployments

### Message Handling
- **Modular message system**: Centralized message templates in separate module for easy localization
- **HTML formatting**: Rich text formatting for better user experience
- **Error handling**: Graceful error handling with user-friendly messages

### Configuration Management
- **Environment-based config**: Bot token and admin credentials loaded from environment variables
- **Runtime validation**: Configuration validation at startup to prevent runtime errors
- **Flexible admin targeting**: Supports both numeric chat IDs and username-based admin identification

## External Dependencies

### Core Framework
- **aiogram**: Primary Telegram Bot API framework providing async bot functionality, FSM, and message handling
- **asyncio**: Python's built-in async library for concurrent operations

### Runtime Dependencies
- **Python 3.7+**: Required for async/await support and modern Python features
- **Telegram Bot API**: External service integration requiring bot token from @BotFather

### Environment Configuration
- **BOT_TOKEN**: Telegram bot authentication token (required)
- **ADMIN_CHAT_ID**: Target chat/user ID for receiving completed applications (required)

### Validation Libraries
- **re (regex)**: Built-in Python module for phone number and input validation
- **datetime**: Built-in Python module for date validation and formatting

The architecture prioritizes simplicity and reliability, using proven async patterns and minimal external dependencies while providing a smooth user experience for visa application collection.