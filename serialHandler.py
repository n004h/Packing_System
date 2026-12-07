import aioserial
import asyncio
from typing import Callable, Awaitable, Coroutine

def getSerialConnection(_port: str) -> aioserial.AioSerial:
    connenction = aioserial.AioSerial(port=_port)
    print(f'Serial: Connected to port: {_port}')
    return connenction



async def incomingSerial(aioserial_instance) -> str:
    buffer = []
    scan = ''
    while scan != '\r':
        scan = (await aioserial_instance.read_async()).decode(errors='ignore')
        buffer.append(scan)
    barcode = ''.join(buffer).strip()   
    #print(f'Serial: Data from recieved: {barcode}')
    return barcode    

#def generateBarcodeAwaiter(barcode_instance) -> Callable[[], Coroutine[None, None, int]]:
#    async def incomingBarcodeOrderNr() -> int:  
#        while 1:
#            orderNr = await incomingSerial(barcode_instance)
#            try: 
#                result = int(orderNr[8:14])
#                return result
#            except Exception:
#                pass
#            
#    return incomingBarcodeOrderNr


async def incomingBarcodeOrderNrFromConn(barcode_instance) -> int:  
    while 1:
        orderNr = await incomingSerial(barcode_instance)
        try: 
            result = int(orderNr[8:14])
            return result
        except Exception:
            pass
    return 0

async def incomingWeightFromConn(scale_instance) -> float:
    while 1:
        text = await incomingSerial(scale_instance)
        try:
            weight = float(text[7:14])
            return weight
        except ValueError: pass
    return 0.0

async def incomingStableWeightFromConn(scale_instance) -> float:
    scale_instance.flush()
    await asyncio.sleep(0.1)
    while 1:
        text = await incomingSerial(scale_instance)
        if not text[:2] == 'ST': 
            print('unstable', text)
            continue #Only if result stable -> too slow
        else: print('stable', text)
        try:
            weight = float(text[7:14])
            return weight
        except ValueError: pass
    return 0.0

async def buttonPressedFromConn(button_instance) -> str:
    while 1:
        button_instance.write(b'CLEAR')
        print('clear')
        msg = await incomingSerial(button_instance)
        print('Button up?', msg)
        if msg[:2] == 'UP': break
    print('pressed')
    button_instance.write(b'CLEAR')
    return 'PRESS'


#def generateButtonAwaiter(button_instance, buttonPressText):
#    async def buttonPressed() -> str:
#        while 1:
#            msg = await incomingSerial(button_instance)
#            print('Button pressed?', msg)
#            if msg[:5] == buttonPressText: break
#        #await asyncio.sleep(0.3)
#        return 'PRESS'
#    return buttonPressed