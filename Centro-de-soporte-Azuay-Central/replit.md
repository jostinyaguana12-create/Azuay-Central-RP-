# Replit.md

## Overview

This is a Discord bot for **AZUAY City RP**, a roleplay community server. The bot manages a **ticket support system** with scheduled operating hours, automatic status updates, and a structured panel for users to open support tickets across different categories (Dudas, Moderación, Administración, Directiva, Fundación). The bot operates in the Ecuador timezone (America/Guayaquil) and provides automated responses based on whether the support center is currently open or closed.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Framework
- **Discord.py** with the `commands.Cog` extension pattern for modular organization
- Uses both traditional prefix commands and Discord's slash commands (`app_commands`)
- Async architecture built on `asyncio`

### Module Structure
- **`main.py`** — Core bot entry point. Handles the ticket panel system, category/role mappings, and ticket channel management. Defines all Discord IDs (channels, categories, roles) as constants at the top of the file.
- **`horario.py`** — Cog module for the schedule/status system. Manages operating hours detection, automatic status channel updates, and schedule-related configuration persistence.

### Ticket System Design
- The bot posts and maintains a support panel embed in a designated channel (`TICKET_CHANNEL_ID`)
- Tickets are organized into 5 categories, each mapped to a Discord category channel and a staff role:
  - Dudas → `CAT_DUDAS` / `ROLE_DUDAS`
  - Moderación → `CAT_MODERACION` / `ROLE_MODERACION`
  - Administración → `CAT_ADMINISTRACION` / `ROLE_ADMINISTRACION`
  - Directiva → `CAT_DIRECTIVA` / `ROLE_DIRECTIVA` (multiple roles)
  - Fundación → `CAT_FUNDACION` / `ROLE_FUNDACION`
- The bot detects ticket creation in specific category channels listed in `CATEGORIAS_TICKETS`
- Logs are sent to a dedicated log channel (`LOG_CHANNEL_ID`)

### Schedule/Hours System
- Operating hours are hardcoded:
  - Monday–Friday: 10:30 AM — 10:30 PM (Ecuador time)
  - Saturday–Sunday: 8:00 AM — 11:50 PM (Ecuador time)
- The `HorarioSystem` cog tracks the current open/closed status and updates a status channel
- Uses a background task loop (`discord.ext.tasks`) to periodically check and update status
- Tracks `last_status` to avoid redundant updates

### Data Persistence
- Configuration is stored as **JSON files** in a `data/` directory
- `data/horario_config.json` stores schedule-related config (e.g., `status_channel_id`)
- The bot auto-creates the `data/` directory and default config files if they don't exist
- No database is used — all persistence is file-based JSON

### Key Design Decisions
1. **File-based JSON storage over a database**: Chosen for simplicity given the small amount of config data. If the bot needs to scale (e.g., storing ticket histories, user data), a database like SQLite or PostgreSQL should be considered.
2. **Hardcoded Discord IDs**: All channel, category, and role IDs are defined as constants at the top of each file. This means the bot is tightly coupled to one specific Discord server. To support multiple servers, these would need to move to per-guild configuration.
3. **Timezone-aware scheduling**: Uses `pytz` with `America/Guayaquil` timezone to ensure correct operating hour detection for the Ecuador-based community.
4. **Cog-based modularity**: The schedule system is separated into its own Cog (`HorarioSystem`) for clean separation of concerns from the main ticket logic.

## External Dependencies

### Python Packages
- **discord.py** (`discord`, `discord.ext`) — Core Discord API wrapper for bot functionality
- **pytz** — Timezone handling for Ecuador/Guayaquil time
- **asyncio** — Async event loop (standard library, used for Discord.py's async patterns)

### External Services
- **Discord API** — The bot connects to Discord's gateway and REST API for all functionality
- No other external APIs, databases, or third-party services are used

### Environment Setup
- The bot token should be provided via environment variable or secure configuration (not visible in the provided code snippets, but standard practice for Discord bots)
- Python 3.8+ required for discord.py v2 features (slash commands, app_commands)
- All content is in **Spanish**, matching the AZUAY City RP community's language