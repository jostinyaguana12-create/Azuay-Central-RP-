import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import os
import datetime
from typing import Union

# Configuración de IDs
TICKET_CHANNEL_ID = 1426443134346465309  # Canal donde se envía el panel
LOG_CHANNEL_ID = 1426443136699465777     # Canal de logs de tickets

# Categorías
CAT_DUDAS = 1426443136699465774
CAT_MODERACION = 1451354391247323378
CAT_ADMINISTRACION = 1451354424537518221
CAT_DIRECTIVA = 1451354492372123789
CAT_FUNDACION = 1451354532637311016

# Roles
ROLE_DUDAS = 1426443132647641290
ROLE_MODERACION = 1451352505668866068
ROLE_ADMINISTRACION = 1451352553400041535
ROLE_DIRECTIVA = [1461167822016090247, 1461167854240927965]
ROLE_FUNDACION = 1451352629023215729

PLANTILLA_BASE = """## 🎫 **Centro Oficial de Soporte – AZUAY City RP**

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

📌 **Importante:**
Si no estás seguro de qué categoría elegir, abre un ticket en **Soporte General** y el equipo se encargará de redirigirlo correctamente.

---

## ⏳ **Tiempo estimado de respuesta**

⏱️ Dentro del horario de atención: **10 a 60 minutos**
🌙 Fuera de horario: **siguiente turno disponible**

---

## 🤝 **Gracias por tu confianza**

Agradecemos tu **respeto, paciencia y compromiso** con un roleplay justo y organizado.
Nuestro equipo está aquí para ayudarte y mantener una experiencia **seria, realista y profesional** dentro de **AZUAY City RP** 🇪🇨
"""

PLANTILLAS = {
    "dudas": """### ❓ **Preguntas / Dudas**

Hola {user_mention}, bienvenido a tu ticket de consultas.

**Por favor, indícanos:**
• Tu duda explicada claramente.
• Canal o contexto donde surgió (si aplica).

---

Agradecemos tu paciencia. El equipo de **AZUAY City RP** te atenderá pronto. 🇪🇨""",

    "soporte": """### 🛠️ **Soporte General**

Hola {user_mention}, bienvenido al área de soporte técnico.

**Por favor, proporciónanos:**
• Tu nombre en Roblox (si aplica).
• Descripción clara de la solicitud.
• Tipo de ayuda (rol, banda, tienda, permisos, etc.).
• Adjunta evidencia si es necesario.

---

Agradecemos tu paciencia. El equipo de **AZUAY City RP** te atenderá pronto. 🇪🇨""",

    "moderacion": """### 🚨 **Moderación**

Hola {user_mention}, este es tu ticket de reporte/apelación.

**Por favor, completa la siguiente información:**
• Usuario o ID del implicado.
• Fecha, hora y lugar del suceso.
• **Evidencia obligatoria** (fotos, videos, logs).
• Motivo detallado.

---

Agradecemos tu paciencia. El equipo de **AZUAY City RP** te atenderá pronto. 🇪🇨""",

    "admin": """### 🏛️ **Administración**

Hola {user_mention}, bienvenido a la gestión administrativa.

**Por favor, indícanos:**
• Tipo de solicitud (CK, permisos, propuestas, etc.).
• Justificación y descripción detallada.
• Documentación o evidencia relevante.

---

Agradecemos tu paciencia. El equipo de **AZUAY City RP** te atenderá pronto. 🇪🇨""",

    "directiva": """### ⚖️ **Directiva (Confidencial)**

Hola {user_mention}, has abierto un canal directo con la Directiva.

**Por favor, detalla tu caso:**
• Nombre del staff implicado (si aplica).
• Descripción detallada y pruebas.
• Testigos (si existen).
• **Nota:** Indica si deseas mantener el anonimato.

---

Agradecemos tu confianza. Este caso será tratado con total transparencia. 🇪🇨""",

    "fundacion": """### 🏢 **Fundación AZUAY City RP**

Hola {user_mention}, bienvenido al departamento institucional.

**Por favor, selecciona e incluye información sobre:**
🤝 Alianzas | 🏴 Robos | 🎥 Contenido | 📩 Contacto Directivo

**Detalles necesarios:**
• Redes sociales (si aplica).
• Explicación detallada de tu propuesta o reclamo.

---

Agradecemos tu interés. El equipo de la Fundación te contactará pronto. 🇪🇨"""
}



class CloseModal(discord.ui.Modal, title='Cerrar Ticket'):
    motivo = discord.ui.TextInput(
        label='Motivo del cierre',
        placeholder='Escribe el motivo por el cual se cierra el ticket...',
        style=discord.TextStyle.paragraph,
        required=True,
        min_length=5
    )

    def __init__(self, creator):
        super().__init__()
        self.creator = creator

    async def on_submit(self, interaction: discord.Interaction):
        motivo_text = self.motivo.value
        await interaction.response.send_message(f"Ticket cerrándose en 5 segundos. Motivo: {motivo_text}")

        # Notificar al creador por DM
        try:
            embed_dm = discord.Embed(
                title="🎫 Ticket Finalizado",
                description=(
                    f"Estimado(a) **{self.creator.name}**,\n\n"
                    "Le informamos que su ticket en el centro de soporte de **AZUAY City RP** ha sido concluido exitosamente.\n\n"
                    f"**Motivo del cierre:**\n`{motivo_text}`\n\n"
                    "Agradecemos su contacto y esperamos haberle brindado la mejor atención posible. "
                    "Si tiene nuevas dudas o requiere asistencia adicional, no dude en abrir un nuevo ticket.\n\n"
                    "Atentamente,\n**Equipo Administrativo de AZUAY City RP** 🇪🇨"
                ),
                color=discord.Color.blue(),
                timestamp=datetime.datetime.now()
            )
            embed_dm.set_footer(text="Azuay City RP - Sistema Automatizado")
            await self.creator.send(embed=embed_dm)
        except:
            pass # DM cerrados

        # Log de la transacción
        log_channel = interaction.guild.get_channel(LOG_CHANNEL_ID)
        if log_channel:
            embed_log = discord.Embed(
                title="🔒 Ticket Cerrado (Log)",
                color=discord.Color.dark_grey()
            )
            embed_log.add_field(name="Ticket", value=interaction.channel.name, inline=True)
            embed_log.add_field(name="Cerrado por", value=interaction.user.mention, inline=True)
            embed_log.add_field(name="Creador", value=self.creator.mention, inline=True)
            embed_log.add_field(name="Motivo", value=motivo_text, inline=False)
            embed_log.timestamp = datetime.datetime.now()
            await log_channel.send(embed=embed_log)

        await asyncio.sleep(5)
        await interaction.channel.delete()

class TicketButtons(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="Selecciona una categoría para abrir un ticket",
        options=[
            discord.SelectOption(label="Preguntas / Dudas", value="dudas", emoji="❓", description="Consultas sobre reglas o roleplay"),
            discord.SelectOption(label="Soporte General", value="soporte", emoji="🛠️", description="Asistencia técnica o general"),
            discord.SelectOption(label="Moderación", value="moderacion", emoji="🚨", description="Reportes o apelaciones"),
            discord.SelectOption(label="Administración", value="admin", emoji="🏛️", description="Gestiones especiales y CK"),
            discord.SelectOption(label="Directiva", value="directiva", emoji="⚖️", description="Sección confidencial de investigación"),
            discord.SelectOption(label="Fundación AZUAY", value="fundacion", emoji="🏢", description="Alianzas y gestión institucional"),
        ],
        custom_id="ticket_select"
    )
    async def select_callback(self, interaction: discord.Interaction, select: discord.ui.Select):
        category_id = None
        role_mention = ""
        category_key = select.values[0]

        if category_key == "dudas":
            category_id = CAT_DUDAS
            role_mention = f"|| <@&{ROLE_DUDAS}> ||"
        elif category_key == "soporte":
            category_id = CAT_DUDAS
            role_mention = f"|| <@&{ROLE_DUDAS}> ||"
        elif category_key == "moderacion":
            category_id = CAT_MODERACION
            role_mention = f"|| <@&{ROLE_MODERACION}> ||"
        elif category_key == "admin":
            category_id = CAT_ADMINISTRACION
            role_mention = f"|| <@&{ROLE_ADMINISTRACION}> ||"
        elif category_key == "directiva":
            category_id = CAT_DIRECTIVA
            role_mention = f"|| <@&{ROLE_DIRECTIVA[0]}> <@&{ROLE_DIRECTIVA[1]}> ||"
        elif category_key == "fundacion":
            category_id = CAT_FUNDACION
            role_mention = f"|| <@&{ROLE_FUNDACION}> ||"

        category = interaction.guild.get_channel(category_id)
        if not category:
            return await interaction.response.send_message("Error: Categoría no encontrada.", ephemeral=True)

        ticket_channel = await interaction.guild.create_text_channel(
            name=f"ticket-{interaction.user.name}",
            category=category,
            overwrites={
                interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
                interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True, attach_files=True, embed_links=True),
            }
        )

        await interaction.response.send_message(f"Ticket creado: {ticket_channel.mention}", ephemeral=True)

        plantilla_raw = PLANTILLAS.get(category_key, "Bienvenido a tu ticket.")
        plantilla = plantilla_raw.format(user_mention=interaction.user.mention)
        
        embed = discord.Embed(
            title=f"🎫 Ticket de {category_key.capitalize()}",
            description=plantilla,
            color=discord.Color.blue()
        )

        # Verificar si existe el banner
        try:
            file = discord.File("assets/banner.png", filename="banner.png")
            embed.set_image(url="attachment://banner.png")
            await ticket_channel.send(content=f"{interaction.user.mention} {role_mention}", embed=embed, file=file, view=TicketActions(interaction.user))
        except FileNotFoundError:
            await ticket_channel.send(content=f"{interaction.user.mention} {role_mention}", embed=embed, view=TicketActions(interaction.user))

class TicketActions(discord.ui.View):
    def __init__(self, creator):
        super().__init__(timeout=None)
        self.creator = creator

    @discord.ui.button(label="Reclamar", style=discord.ButtonStyle.success, custom_id="claim_ticket")
    async def claim(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.administrator:
            return await interaction.response.send_message("Solo administradores pueden reclamar.", ephemeral=True)

        button.disabled = True
        button.label = f"Reclamado por {interaction.user.name}"

        new_overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            self.creator: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }

        await interaction.channel.edit(overwrites=new_overwrites)
        await interaction.response.edit_message(view=self)
        await interaction.followup.send(f"El ticket ha sido reclamado por {interaction.user.mention} y ahora es privado.")

    @discord.ui.button(label="Cerrar", style=discord.ButtonStyle.danger, custom_id="close_ticket")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CloseModal(self.creator))

class Bot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        self.add_view(TicketButtons())
        try:
            await self.load_extension("horario")
        except Exception as e:
            print(f"Error cargando extensión horario: {e}")
        await self.tree.sync()

bot = Bot()

@bot.event
async def on_ready():
    print(f"Bot conectado como {bot.user}")
    channel = bot.get_channel(TICKET_CHANNEL_ID)
    if channel:
        embed = discord.Embed(
            title="🎫 Centro Oficial de Soporte – AZUAY City RP",
            description=PLANTILLA_BASE,
            color=discord.Color.gold()
        )
        embed.set_footer(text="Azuay City RP - Sistema de Soporte Oficial")
        try:
            file = discord.File("assets/banner.png", filename="banner.png")
            embed.set_image(url="attachment://banner.png")
            # Enviar mensaje nuevo o editar el último si es posible (aquí siempre envía uno nuevo para asegurar visibilidad)
            await channel.send(embed=embed, file=file, view=TicketButtons())
        except FileNotFoundError:
            await channel.send(embed=embed, view=TicketButtons())

@bot.hybrid_command(name="add", description="Añadir un usuario o rol al ticket")
@app_commands.describe(target="Usuario o rol a añadir")
async def add(ctx, target: Union[discord.Member, discord.Role]):
    if not ctx.channel.name.startswith("ticket-"):
        return await ctx.send("Este comando solo funciona en tickets.")
    await ctx.channel.set_permissions(target, read_messages=True, send_messages=True)
    await ctx.send(f"{target.mention} ha sido añadido al ticket.")

@bot.hybrid_command(name="remove", description="Eliminar un usuario o rol del ticket")
@app_commands.describe(target="Usuario o rol a eliminar")
async def remove(ctx, target: Union[discord.Member, discord.Role]):
    if not ctx.channel.name.startswith("ticket-"):
        return await ctx.send("Este comando solo funciona en tickets.")
    await ctx.channel.set_permissions(target, overwrite=None)
    await ctx.send(f"{target.mention} ha sido eliminado del ticket.")

class TraspasarView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="Selecciona la nueva categoría",
        options=[
            discord.SelectOption(label="Soporte (General/Dudas)", value="soporte", emoji="🛠️"),
            discord.SelectOption(label="Moderación", value="moderacion", emoji="🚨"),
            discord.SelectOption(label="Administración", value="admin", emoji="🏛️"),
            discord.SelectOption(label="Directiva", value="directiva", emoji="⚖️"),
            discord.SelectOption(label="Fundación", value="fundacion", emoji="🏢"),
        ],
        custom_id="traspasar_select"
    )
    async def select_callback(self, interaction: discord.Interaction, select: discord.ui.Select):
        category_key = select.values[0]
        category_id = None
        
        if category_key == "soporte":
            category_id = CAT_DUDAS
        elif category_key == "moderacion":
            category_id = CAT_MODERACION
        elif category_key == "admin":
            category_id = CAT_ADMINISTRACION
        elif category_key == "directiva":
            category_id = CAT_DIRECTIVA
        elif category_key == "fundacion":
            category_id = CAT_FUNDACION

        category = interaction.guild.get_channel(category_id)
        if not category:
            return await interaction.response.send_message("Error: Categoría no encontrada.", ephemeral=True)

        await interaction.channel.edit(category=category)
        await interaction.response.send_message(f"Ticket traspasado a la categoría: **{category_key.capitalize()}**", ephemeral=False)

@bot.hybrid_command(name="traspasar", description="Traspasar el ticket a otra categoría")
async def traspasar(ctx):
    # ID del rol permitido
    ALLOWED_ROLE_ID = 1426443132622602299
    
    if not any(role.id == ALLOWED_ROLE_ID for role in ctx.author.roles) and not ctx.author.guild_permissions.administrator:
        return await ctx.send("No tienes permiso para usar este comando.", ephemeral=True)
        
    if not ctx.channel.name.startswith("ticket-"):
        return await ctx.send("Este comando solo funciona en tickets.", ephemeral=True)
    
    embed = discord.Embed(
        title="🔄 Traspasar Ticket",
        description="Selecciona la categoría a la que deseas mover este ticket:",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=TraspasarView(), ephemeral=True)

@bot.hybrid_command(name="liberar", description="Liberar el ticket (reclamar)")
async def liberar(ctx):
    if not ctx.channel.name.startswith("ticket-"):
        return await ctx.send("Este comando solo funciona en tickets.")
    if not ctx.author.guild_permissions.administrator:
        return await ctx.send("Solo administradores pueden liberar tickets.")
    await ctx.send(f"Ticket liberado por {ctx.author.mention}. Ahora es privado.")
    await ctx.channel.edit(overwrites={
        ctx.guild.default_role: discord.PermissionOverwrite(read_messages=False),
        ctx.author: discord.PermissionOverwrite(read_messages=True, send_messages=True)
    })

if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if token:
        bot.run(token)
