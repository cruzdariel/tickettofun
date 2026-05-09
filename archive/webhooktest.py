from nicegui import app, ui
from fastapi import Request, HTTPException

# just to keep things consistent
HOOK_PATH = '/hook/simple'
TOKEN = 'super-secret'  # must match Apps Script

@app.post(HOOK_PATH)
async def webhook(request: Request):
    token = request.headers.get('X-Token')
    if token != TOKEN:
        raise HTTPException(status_code=401, detail='bad token')

    data = await request.json()
    # our Apps Script will send { "answer": "..." }
    answer = data.get('answer')
    print(f'📩 New Form Response: {answer}')
    return {'ok': True}

with ui.card():
    ui.label('Listening for Google Form submissions...')

ui.run(host='0.0.0.0', port=8080)