import discord
from discord.ext import commands, tasks
from discord import app_commands
import datetime
import pytz
import os
import json
import asyncio

# Zona horaria de AZUAY City
TZ_ECUADOR = pytz.timezone('America/Guayaquil')

# Categorías donde el bot detectará la creación de tickets
CATEGORIAS_TICKETS = [
    1426443136699465774,
    1451354391247323378,
    1451354424537518221,
    1451354492372123789,
    1451354532637311016
]

HORARIO_DATA_FILE = "data/horario_config.json"

def ensure_horario_data():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(HORARIO_DATA_FILE):
        with open(HORARIO_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump({"status_channel_id": None}, f, indent=4, ensure_ascii=False)

def get_horario_config():
    ensure_horario_data()
    with open(HORARIO_DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_horario_config(data):
    with open(HORARIO_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

class HorarioSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.last_status = None
        self.plantilla = """## 🎫 **Centro Oficial de Soporte – AZUAY City RP**

👋 **Bienvenido al Centro de Tickets Oficial de AZUAY City RP**, el espacio donde podrás realizar **consultas, solicitudes, reportes y gestiones administrativas** dentro del servidor.

📌 **Antes de abrir un ticket**, lee con atención toda la información para evitar retrasos en tu atención.

---

## ⏰ **Horarios de Atención**

🗓️ **Lunes a Viernes:**
🕥 10:30 AM — 10:30 PM

🗓️ **Sábados y Domingos:**
🕗 8:00 AM — 11:50 PM

📩 Fuera de este horario, tu ticket será recibido y respondido en el **siguiente turno disponible**.

---

## 📜 **Reglamento General de Tickets**

⚠️ Para una atención correcta y ordenada, cumple lo siguiente:

• Crea **solo un ticket por tema o solicitud**.
• Abrir varios tickets por lo mismo retrasará la revisión.
• Mantén siempre un **tono respetuoso y formal**.
• Adjunta **toda la evidencia necesaria** (capturas, videos, fechas, etc.).
• Describe tu caso de forma **clara y completa**.
• Evita mensajes sin contexto o incompletos.
• El tiempo de respuesta puede variar según la complejidad del caso.

---

## 🗂️ **Categorías Disponibles**

### ❓ **Preguntas / Dudas**

Espacio para resolver dudas sobre **reglas, roleplay o funcionamiento del servidor**.

Incluye:
• Tu nombre en Discord.
• Tu duda explicada claramente.
• Canal o contexto donde surgió (si aplica).

---

### 🛠️ **Soporte General**

Asistencia técnica o solicitudes generales.

Incluye:
• Tu nombre en Discord y Roblox (si aplica).
• Descripción clara de la solicitud.
• Tipo de ayuda requerida (rol, banda, tienda, permisos, etc.).
• Evidencia o capturas si son necesarias.

---

### 🚨 **Moderación**

Para **reportes, apelaciones o problemas con usuarios**.

Incluye:
• Tu nombre en Discord.
• Usuario o ID del implicado.
• Fecha, hora y lugar del suceso.
• Evidencia (fotos, videos, logs).
• Motivo del reporte o apelación.

---

### 🏛️ **Administración**

Gestiones especiales y solicitudes administrativas.

Incluye:
• Tu nombre en Discord y Roblox (si aplica).
• Tipo de solicitud (CK, permisos, propuestas, etc.).
• Justificación y descripción detallada.
• Evidencia o documentación relevante.

---

### ⚖️ **Directiva**

Sección **confidencial** encargada de investigar al staff y garantizar la transparencia interna.

Incluye:
• Tu nombre en Discord.
• Nombre del staff implicado (si lo sabes).
• Descripción detallada del caso.
• Pruebas y evidencias.
• Testigos (si existen).
• Indica al inicio si deseas **anonimato**.

---

### 🏢 **Fundación AZUAY City RP**

Departamento encargado de la **imagen, relaciones y gestión institucional** del servidor.

Incluye:
• Tu nombre en Discord y redes (si aplica).
• Tipo de solicitud:
🤝 Alianzas
🏴 Reclamar robos
🎥 Postulación a creador de contenido
📩 Contacto con un directivo
🚨 Reportar a un directivo o coordinador
🗣️ Hablar con un coordinador
• Explicación detallada y evidencia (si corresponde).

---

## 📝 **Cómo abrir tu ticket**

🔘 Presiona el botón de la categoría correspondiente.
🔒 Se creará un **canal privado** donde podrás completar tu solicitud siguiendo las instrucciones del mensaje inicial.

📌 **Important:**
Si no estás seguro de qué categoría elegir, abre un ticket en **Soporte General** y el equipo se encargará de redirigirlo correctamente.

---

## ⏳ **Tiempo estimado de respuesta**

⏱️ Dentro del horario de atención: **10 a 60 minutos**
🌙 Fuera de horario: **siguiente turno disponible**

---

## 🤝 **Gracias por tu confianza**

Agradecemos tu **respeto, paciencia y compromiso** con un roleplay justo y organizado.
Nuestro equipo está aquí para ayudarte y mantener una experiencia **seria, realista y profesional** dentro de **AZUAY City RP** 🇪🇨"""
        self.check_schedule.start()

    def is_open(self):
        now = datetime.datetime.now(TZ_ECUADOR)
        weekday = now.weekday()
        current_time = now.time()

        if 0 <= weekday <= 4:  # Lunes a Viernes
            start = datetime.time(10, 30)
            end = datetime.time(22, 30)
        else:  # Sábado y Domingo
            start = datetime.time(8, 0)
            end = datetime.time(23, 50)

        return start <= current_time <= end

    @commands.Cog.listener()
    async def on_ready(self):
        if not self.check_schedule.is_running():
            self.check_schedule.start()
        print("📌 Sistema de Horarios Iniciado Correctamente")

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel: discord.abc.GuildChannel):
        if isinstance(channel, discord.TextChannel):
            if channel.category_id in CATEGORIAS_TICKETS:
                # Solo enviar si NO estamos abiertos
                if not self.is_open():
                    # Esperar a que el canal esté listo y el mensaje inicial se envíe
                    await asyncio.sleep(5)
                    await self.send_status_message(channel, False)

    @tasks.loop(minutes=1)
    async def check_schedule(self):
        config = get_horario_config()
        status_channel_id = config.get("status_channel_id")

        if not status_channel_id:
            return

        channel = self.bot.get_channel(status_channel_id)
        if not channel:
            return

        current_status = "OPEN" if self.is_open() else "CLOSED"
        if current_status != self.last_status:
            # Solo actualizar si el estado cambió de verdad para evitar duplicados
            self.last_status = current_status
            await self.send_status_message(channel, self.is_open())

    async def send_status_message(self, channel, is_open):
        now = datetime.datetime.now(TZ_ECUADOR)

        if is_open:
            title = "🟢 SOPORTE ABIERTO"
            color = discord.Color.green()
            desc = (
                "El equipo de Soporte de **AZUAY City RP 🇪🇨** está disponible 🚑\n\n"
                "📌 Los tickets se atienden por orden de llegada.\n"
                "📌 Tiempo de respuesta rápido.\n"
                "📌 Adjunta pruebas si es necesario.\n\n"
                "¡Gracias por comunicarte con nosotros! 🇪🇨"
            )
        else:
            title = "🔴 SOPORTE CERRADO"
            color = discord.Color.red()
            desc = (
                "Actualmente nos encontramos **fuera de horario** 🕐\n\n"
                "📌 Tu ticket será atendido en el siguiente horario disponible.\n"
                "📌 Por favor no dupliques tickets.\n\n"
                "Gracias por tu paciencia ❤️"
            )

        embed = discord.Embed(title=title, description=desc, color=color)
        embed.add_field(
            name="🕐 Horarios de Atención",
            value="**Lunes a Viernes:** 10:30 AM — 10:30 PM\n"
                  "**Sábados y Domingos:** 8:00 AM — 11:50 PM",
            inline=False
        )
        embed.set_footer(text=f"Sistema Automático • AZUAY City RP 🇪🇨 🏙️")
        embed.timestamp = now

        await channel.send(embed=embed)

async def setup(bot):
    await bot.add_cog(HorarioSystem(bot))
