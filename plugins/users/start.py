from typing import Union

from pyrogram import Client, filters
from pyrogram.errors import BadRequest
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from database import cur, save
from utils import create_mention, get_info_wallet


@Client.on_message(filters.command(["start", "menu"]))
@Client.on_callback_query(filters.regex("^start$"))
async def start(c: Client, m: Union[Message, CallbackQuery]):
    user_id = m.from_user.id

    rt = cur.execute(
        "SELECT id, balance, balance_diamonds, refer FROM users WHERE id=?", [user_id]
    ).fetchone()

    if isinstance(m, Message):
        refer = (
            int(m.command[1])
            if (len(m.command) == 2)
            and (m.command[1]).isdigit()
            and int(m.command[1]) != user_id
            else None
        )

        if rt[3] is None:
            if refer is not None:
                mention = create_mention(m.from_user, with_id=False)

                cur.execute("UPDATE users SET refer = ? WHERE id = ?", [refer, user_id])
                try:
                    await c.send_message(
                        refer,
                        text=f"<b>🎁 Parabéns, o usuário {mention} se vinculou com seu link de afiliado e você receberá uma porcentagem do que o mesmo adicionar no nosso bot</b>",
                    )
                except BadRequest:
                    pass

    kb = InlineKeyboardMarkup(
        inline_keyboard=[

             [InlineKeyboardButton("🎫 LOGINS", callback_data="comprar_log")],
            [
                
                InlineKeyboardButton("💸 COMPRAR SALDO", callback_data="add_saldo"),
                InlineKeyboardButton("🎁 RESGATAR GIFT", callback_data="gift"),
            ],
            [
                
                InlineKeyboardButton("📎 CANAL DE REF", url="https://t.me/cardingsdo7"),
                InlineKeyboardButton("📬 TROCAR PONTOS", callback_data="swap"),
            ],
            [
                InlineKeyboardButton("💼 CARTEIRA", callback_data="user_info"),
                InlineKeyboardButton("⚙ SUPORTE", url="t.me/nobrekitado"),
            ],
        ]
    )

    bot_logo, news_channel, support_user = cur.execute(
        "SELECT main_img, channel_user, support_user FROM bot_config WHERE ROWID = 0"
    ).fetchone()

    start_message = f"""<a href="https://i.ibb.co/KDswKrF/IMG-0423.jpg">⭐</a> <b> Olá {m.from_user.first_name} Seja bem vindo a melhor store do telegram com material de qualidade e digno de reconhecimento!!</b>

<b>❓ Dúvidas - chame o Suporte: @nobrekitado</b>
<b>💰 Faça recargas rapidamente pelo /pix!</b>
<b>⚠️ Acesse pelo navegador 4G</b>
<b>Todos os logins</b>
<b>⚠️ 10 min pra acessar e conferir qualquer erro!</b>
<b>⚠️ Não garanto sua aprovação e nem trampo!</b>
<b>⚠️ Lembre-se de que, após o pagamento, seu saldo</b> <b>será creditado automaticamente e aparecerá em seu</b> <b>perfil!.</b>
<b>⚠️ Aproveite o nosso sistema de afiliados!</b> <b>Basta</b> <b>copiar o seu link de afiliado na seção</b> <b>"Perfil" e</b> <b>compartilhá-lo com seus</b> <b>amigos. Cada vez que um</b> <b>indicado seu</b> <b>adicionar saldo,</b> <b>você receberá</b> <b>instantaneamente 10% do valor.</b>
<b>✅ Garantia de loggin antigo com compras aprovadas!</b>
<b>✅ Garantimos os logins sem cancelamentos de compras!</b>
<b>✅ Garantimos acesso ao email em todos os logins!</b>
_____________________________________
{get_info_wallet(user_id)}
_____________________________________"""

    if isinstance(m, CallbackQuery):
        send = m.edit_message_text
    else:
        send = m.reply_text
    save()
    await send(start_message, reply_markup=kb)
