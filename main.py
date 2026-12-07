import tkinter 
from tkinter import ttk
import tkinter.simpledialog
import asyncio
import pymssql
from PIL import ImageTk, Image
import os
import sys
import random
import cv2
import logging
import textwrap
from typing import Callable, Any
from enum import Enum
import collections
from functools import partial
import glob

from regvarHandler import *
from config import *
from item import *
from serialHandler import *
from webcamHandler import *
from emailHandler import *
from databaseHandler import *
from printerHandler import *

#Get changable variables from Regristry if available
regvars = get_local_regvars(r"SOFTWARE\\RegVarsWehrsdorf\\")
BARCODE_PORT = str(regvars.get('BEB_BARCODE_PORT', DEFAULT_BARCODE_PORT))
SCALE_PORT = str(regvars.get('BEB_SCALE_PORT', DEFAULT_SCALE_PORT))
BUTTON_PORT = str(regvars.get('BEB_BUTTON_PORT', DEFAULT_BUTTON_PORT))
CAMERA_ID_BOX = int(regvars.get('BEB_CAMERA_ID_BOX', DEFAULT_CAMERA_ID_BOX))
CAMERA_ID_SCALE = int(regvars.get('BEB_CAMERA_ID_SCALE', DEFAULT_CAMERA_ID_SCALE))
CAMERA_PICTURE_DIR = str(regvars.get('BEB_CAMERA_PICTURE_DIR', DEFAULT_CAMERA_PICTURE_DIR))
USER = str(regvars.get('BEB_DEFAULT_USER', DEFAULT_USER))
EMAIL_PASSWORD = str(regvars.get('BEB_EMAIL_PASSWORD', DEFAULT_EMAIL_PASSWORD))
EMAIL_PORT = int(regvars.get('BEB_EMAIL_PORT', DEFAULT_EMAIL_PORT))
EMAIL_RECEIVER = str(regvars.get('BEB_EMAIL_RECEIVER', DEFAULT_EMAIL_RECEIVER))
EMAIL_SENDER = str(regvars.get('BEB_EMAIL_SENDER', DEFAULT_EMAIL_SENDER))
ITEM_WEIGHT_DEVIATION = float(regvars.get('BEB_ITEM_WEIGHT_DEVIATION', DEFAULT_ITEM_WEIGHT_DEVIATION))
ITEM_WEIGHT_MIN_VIABLE = float(regvars.get('BEB_ITEM_WEIGHT_MIN_VIABLE', DEFAULT_ITEM_WEIGHT_MIN_VIABLE))

mailInformation = (EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_PORT, EMAIL_RECEIVER)

logger = logging.getLogger(__name__)




class App:
    async def exec(self):
        self.window = Window(asyncio.get_event_loop())
        await self.window.show()




async def eitherOf(funcs: list[Callable]) -> tuple[str, Any]:
    """Returns the name and result of the first function to finish"""
    tasks = list()
    for i, func in enumerate(funcs):
        tasks.append(asyncio.create_task(func(), name=func.__name__))
    finished, unfinished = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)

    for task in unfinished:
        task.cancel()
    await asyncio.wait(unfinished)#TODO: remove?

    firstToFinish = next(iter(finished)) #only one in list
    result = firstToFinish.result()
    nameOfFinishedTask: str = firstToFinish.get_name()

    return (nameOfFinishedTask, result) 

async def whileTryExcept(tryFunction: Callable, tryArgs, exception: type, exceptFunction: Callable, exceptArgs, intervalSeconds=1) -> Any:
    while 1:
        try:
            result = tryFunction(*tryArgs)
            print(tryArgs, result)
            return result
        except: #exception: ??
            exceptFunction(*exceptArgs)
        await asyncio.sleep(intervalSeconds)


itemSkipEvent = asyncio.Event()
order_canceled_Event = asyncio.Event()

class Window(tkinter.Tk):
    def __init__(self, loop):
        self.loop = loop
        self.root = tkinter.Tk()

        #self.boolvar = tk.BooleanVar(name ="bool")

        #def press(self):
        #    print('pressed')
            #root.setvar(name ="bool", value = True)
        #self.root.setvar(name ="bool", value = False)
        #self.root.bind('<Return>', lambda event: self.root.setvar(name ="bool", value = True))
        #buttonPressedEvent = asyncio.Event()
        #self.root.bind('<Return>', lambda event: buttonPressedEvent.set())

        self.root.state('zoomed')
        self.root.title("BEB")

        self.root.protocol("WM_DELETE_WINDOW", lambda: self.cancel())

        self.animation = "░▒▒▒▒▒"

        self.label = tkinter.Label(text="")
        self.label.grid(row=0, columnspan=2, padx=(8, 8), pady=(16, 0))

        self.label2 = tkinter.Label(text="", font=("Arial", 25))
        self.label2.grid(row=3, columnspan=5, padx=(8, 8), pady=(16, 0))

        self.item_counter = tkinter.Label(text="", font=("Arial", 25))
        self.item_counter.grid(row=3, column=60, padx=(8, 8), pady=(16, 0))

        #self.progressbar = ttk.Progressbar(length=280)
        #self.progressbar.grid(row=1, columnspan=2, padx=(8, 8), pady=(16, 0))

        img = ImageTk.PhotoImage('RGB' ,(300, 300))

        self.imgLabel = tkinter.Label(image=img)
        self.imgLabel.grid(row=4, column=3)
        #self.imgLabel.image = img

        
        self.button_skip = tkinter.Button(text="Artikel überspringen", width=20, command=lambda: itemSkipEvent.set())
        self.button_skip.grid(row=2, column=0, sticky=tkinter.W, padx=8, pady=8)

        self.button_cancel_order = tkinter.Button(text="Auftrag abbrechen", width=20, command=lambda: order_canceled_Event.set())
        self.button_cancel_order.grid(row=2, column=1, sticky=tkinter.W, padx=8, pady=8)

        #button_non_block = tk.Button(text="Start", width=10, command=lambda: self.loop.create_task(self.mainLoop()))
        #button_non_block.grid(row=2, column=1, sticky=tk.W, padx=8, pady=8)
        self.loop.create_task(self.mainLoop())

    async def show(self):
        while True:
            self.label["text"] = self.animation
            self.animation = self.animation[1:] + self.animation[0]
            self.root.update()
            await asyncio.sleep(.1)

    def cancel(self):
        #TODO: still errors when canceling
        # get all running tasks
        tasks = asyncio.all_tasks()
        # get the current task
        current = asyncio.current_task()
        # remove current task from all tasks
        if not current is None:
            tasks.remove(current)
        # cancel all remaining running tasks
        for task in tasks:
            task.cancel()
        self.root.destroy()

    def displayText(self, text='', interval=70):
        #self.label2['text'] = '\n'.join(textwrap.wrap(text, width=interval, break_long_words=False))
        self.label2['text'] = text
        print(f'Text: {text}')

    def display_count(self, text='', color=None):
        self.item_counter['text'] = text
        if color is None: return
        try:
            self.item_counter.config(bg=color)
        except:
            pass
        print(f'Text: {text}')

    def displayImage(self, imagePath=None):
        fixLen = 600
        if imagePath == None: 
            img = ImageTk.PhotoImage('RGB' ,(fixLen, fixLen)) #No Path -> Image cleared
        else:
            try:
                loadImg = Image.open(imagePath)
                width, height = loadImg.size
                factor = height/fixLen
                img = ImageTk.PhotoImage(loadImg.resize((int(width/factor), fixLen)))
                print(f'Image: Displaying {imagePath}')
            except:
                img = ImageTk.PhotoImage(Image.open(IMG_NOT_FOUND))
                print(f'Image: not Found! Given Path: {imagePath}')
        self.imgLabel.configure(image=img)
        self.imgLabel.image = img




    async def mainLoop(self):   #TODO: Not realy a loop??
        dbConnection = None
        while 1:
            password = tkinter.simpledialog.askstring("Password", f"{HOST}/{DATABASE}/{USER}\nEnter password:", show='*')
            if password is None: continue
            dbConnection = getDBConnection(DATABASE, HOST, USER, password)
            if not dbConnection is None: break

        barcodeScanner = await whileTryExcept(getSerialConnection, (BARCODE_PORT,), 
                                        Exception, 
                                        self.displayText, (f'Barcode Scanner an {BARCODE_PORT} nicht gefunden',))
        button = await whileTryExcept(getSerialConnection, (BUTTON_PORT,), 
                                        Exception, 
                                        self.displayText, (f'Button an {BUTTON_PORT} nicht gefunden',))
        scale = await whileTryExcept(getSerialConnection, (SCALE_PORT,), 
                                        Exception, 
                                        self.displayText, (f'Waage an {SCALE_PORT} nicht gefunden',))
        cameraBox = await whileTryExcept(cv2.VideoCapture, (CAMERA_ID_BOX, cv2.CAP_DSHOW), 
                                        Exception, 
                                        self.displayText, (f'Karton Kamera {CAMERA_ID_BOX} nicht gefunden',))
        cameraScale = await whileTryExcept(cv2.VideoCapture, (CAMERA_ID_SCALE, cv2.CAP_DSHOW), 
                                        Exception, 
                                        self.displayText, (f'Waagen Kamera {CAMERA_ID_SCALE} nicht gefunden',))

        cameraBox.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cameraBox.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cameraScale.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cameraScale.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.displayText()

        #itemSkipEvent = asyncio.Event()
        #self.root.bind('<Return>', lambda event: buttonPressEvent.set())

        #async def buttonPressedOld() -> None:
        #    buttonPressEvent.clear()
        #    await buttonPressEvent.wait()  
        #    buttonPressEvent.clear()

        async def itemSkipped() -> None:
            itemSkipEvent.clear()
            await itemSkipEvent.wait()  

        async def order_canceled() -> None:
            order_canceled_Event.clear()
            await order_canceled_Event.wait()  

        def incomingBarcodeOrderNr(): return incomingBarcodeOrderNrFromConn(barcodeScanner) 
        def incomingStableWeight(): return incomingStableWeightFromConn(scale)
        def incomingWeight(): return incomingWeightFromConn(scale)
        def buttonPressed(): return buttonPressedFromConn(button)


        self.all_items_on_scale = False
        async def item_counter_display(item: Item, weigth_already_on_scale: float) -> None:
            self.all_items_on_scale = False
            #weigth_already_on_scale = await incomingStableWeight()
            while 1:
                currentWeightOnScale = await incomingWeight()
                currentItemWeightOnScale = currentWeightOnScale - weigth_already_on_scale
                currentItemAmountOnScale = int(currentItemWeightOnScale / item.mass)
                if currentItemAmountOnScale < item.amount:
                    self.all_items_on_scale = False
                    self.display_count(f'{currentItemAmountOnScale} von {item.amount}', color='red') #\nCO: {weightOfContainer}, BL: {weight_already_on_scale}, \nOS: {currentItemAmountOnScale} Item: {item.mass}, CW: {currentWeightOnScale}
                else:
                    self.all_items_on_scale = True
                    self.display_count(f'{currentItemAmountOnScale} von {item.amount}\nStückzahl erreicht', color='green')


  
        #Get container weight   
        self.displayText('Bitte leeren Behälter auf Waage legen')
        weightOnScale = 0
        while weightOnScale < MIN_CONTAINER_WEIGHT:
            weightOnScale = await incomingStableWeight()
        weightOfContainer = weightOnScale
        print(f'Weight of Container: {weightOfContainer}')


        while 1: #main loop
            order_nr = int()
            order_drawing_path = str()
            order_items: list[Item] = list()

            unfinishedOrderNrs = executeGetQuerry(dbConnection, QUERRY_SELECT_UNFINISHED_ORDERNRS)
            self.displayText(f'Bitte Barcode scannen oder pausierten \nAuftrag fortsetzen(Barcode scannen)\nPausierte Aufträge: {unfinishedOrderNrs}')

            #Get valid itemlist for ordernr
            while 1:
                order_nr = await incomingBarcodeOrderNr() 
                #order_drawing_path_default = f'//Troja/AUFTRAG_JPG/{order_nr}01.jpg'
                order_drawing_path = f'//Troja/AUFTRAG_JPG/{order_nr}01.jpg'
                order_drawing_paths = [order_drawing_path] + glob.glob(f'//Troja/AUFTRAG_JPG/{order_nr}01??.jpg') #Maybe additional drawings

                order_items = getRemainingItemlistFromOrderNr(dbConnection, order_nr) 
                if len(order_items) == 0:
                    self.displayText(f'Keine verbleibende Artikel im Auftrag.\nBitte anderen Barcode scannen\nPausierte Aufträge: {unfinishedOrderNrs}')
                    continue

                order_status = executeGetQuerry(dbConnection, QUERRY_GET_ORDER_STATUS, order_nr)
                match order_status:
                    case ['erledigt']:
                        self.displayText(f'Auftrag bereits erledigt.\nBitte anderen Barcode scannen\nPausierte Aufträge: {unfinishedOrderNrs}')
                        continue
                    case ['unvollständig']:
                        self.displayText(f'Pausierter Auftrag ausgewählt: {order_nr}. \nBitte mit angefangenen Karton weitermachen. \nMit Knopf bestätigen')
                        await buttonPressed()
                        break
                    case _: #Order not yet processed
                        itemslist_print_date = executeGetQuerry(dbConnection, QUERRY_GET_PRINT_DATE, order_nr)
                        if len(itemslist_print_date) > 0: 
                            self.displayText(f'Achtung: Auftrag bereits am {itemslist_print_date} gedruckt.\nBitte anderen Barcode scannen\nPausierte Aufträge: {unfinishedOrderNrs}')
                            continue
                        executeSetQuerry(dbConnection, QUERRY_SET_ORDER_STATUS_PENDING, order_nr)
                        executeSetQuerry(dbConnection, QUERRY_SET_PRINT_DATE_NOW, order_nr)
                        printText([f'  Kommissionierliste für Auftragsnummer: {order_nr}'] + 
                                  [f'  {item.amount} Stk. {item.name}' for item in sorted(order_items, key=lambda b: b.bagGroup)] + 
                                  ['', '  Alle verpackten Artikel wurden gewogen, fotografiert und archiviert'])
                        for path in order_drawing_paths:
                            printImage(path) 
                        break


            
            #Seperate items in big items and bags
            bags_dict: dict[str, Bag] = {}
            bigItemsFirst: list[Item] = []
            bigItems: list[Item] = []
            bigItemsLast: list[Item] = []
            for item in order_items: 
                match item.bagGroup:
                    case 'KARTON_ERSTE': bigItemsFirst.append(item)
                    case 'KARTON': bigItems.append(item)
                    case 'KARTON_LETZTE': bigItemsLast.append(item)
                    case 'SOLO': bags_dict['SOLO-'+item.name] = Bag('SOLO-'+item.name, [item])
                    case bagGroup:
                        if not bagGroup in bags_dict:
                            bags_dict[bagGroup] = Bag(bagGroup, list())
                        bags_dict[bagGroup].items.append(item)

            bags: list[Bag] = list(bags_dict.values())
            for bag in bags:
                bag.items.sort(key=lambda item: item.mass, reverse=True)

            bigItemsLast.append(Item('1', 'Zeichnung und Stückliste', '0', order_drawing_path, '1', 'KARTON'))

            items_and_bags: list[Item | Bag] = bigItemsFirst + bigItems + bags + bigItemsLast

            #display all items
            cancel_order = False
            bagNr = 0
            for item_or_bag in items_and_bags:
                match item_or_bag:
                    case Item():
                        item = item_or_bag

                        self.displayText(f'{item.number} {item.name}:   {item.amount}\n In Karton.\nWenn Stückzahl erreicht Knopf drücken.')
                        self.displayImage(item.picturePath)

                        task_name, _task_result = await eitherOf([buttonPressed, itemSkipped, order_canceled])
                        match task_name:
                            case buttonPressed.__name__: 
                                executeSetQuerry(dbConnection, QUERRY_UPDATE_ITEM_PACKED_AMOUNT, (item.amount, item.number, order_nr))
                                await takePicture(cameraBox, f'{CAMERA_PICTURE_DIR}/AB{order_nr}-AR{item.number}-AN{item.amount}', crop=True)
                            case itemSkipped.__name__:
                                executeSetQuerry(dbConnection, QUERRY_UPDATE_ITEM_PACKED_AMOUNT, (0, item.number, order_nr))
                            case order_canceled.__name__:
                                cancel_order = True
                                break

                    case Bag():
                        bag = item_or_bag
                        
                        bagNr = bagNr + 1
                        weight_already_on_scale = weightOfContainer
                        for item in bag.items:     
                            counter_updater = None
                            if item.mass < ITEM_WEIGHT_MIN_VIABLE:
                                self.displayText(f'{item.number} {item.name}:   {item.amount}\n Auf Waage.\nWenn Stückzahl erreicht Knopf drücken.\n Gewicht zu niedrig für Messung')
                            else:
                                #weight_already_on_scale = 0.0
                                #self.displayText('Warten auf Waage\nBehälter sollte auf Waage stehen')
                                #await asyncio.sleep(1) #TODO ?????
                                #for i in range(20):
                                #    _ = await incomingStableWeight()
                                #while weight_already_on_scale < (weightOfContainer - 2):#min container weight + maybe prev. items
                                #    weight_already_on_scale = await incomingStableWeight()
                                #    self.displayText(f'Warten auf Waage\nBehälter sollte auf Waage stehen\nBehälter: {weightOfContainer}, Aktuell: {weight_already_on_scale}')#TODO: remove
                                #    await asyncio.sleep(0.1)
                                counter_updater = asyncio.ensure_future(item_counter_display(item, weight_already_on_scale))
                                self.displayText(f'{item.number} {item.name}:   {item.amount}\n Auf Waage.\nWenn Stückzahl erreicht Knopf drücken.')

                            self.displayImage(item.picturePath)

                            task_name, _task_result = await eitherOf([buttonPressed, itemSkipped, order_canceled])
                            if not counter_updater is None: 
                                counter_updater.cancel()#TODO: wait for completion?????
                                weight_already_on_scale = await incomingWeight()#maybe needed for the next item in same bag TODO maybe switch 
                            match task_name:
                                case buttonPressed.__name__:  
                                    if not self.all_items_on_scale: 
                                        self.displayText(f'{item.number} {item.name}:   {item.amount}\n Auf Waage.\nStückzahl eventuell Falsch.\nNochmal mit Knopf bestätigen')
                                        await buttonPressed()
                                    executeSetQuerry(dbConnection, QUERRY_UPDATE_ITEM_PACKED_AMOUNT, (item.amount, item.number, order_nr))
                                    await takePicture(cameraScale, f'{CAMERA_PICTURE_DIR}/AB{order_nr}-BE{bagNr}-AR{item.number}-AN{item.amount}') 
                                case itemSkipped.__name__:
                                    executeSetQuerry(dbConnection, QUERRY_UPDATE_ITEM_PACKED_AMOUNT, (0, item.number, order_nr))
                                case order_canceled.__name__:
                                    cancel_order = True

                            self.display_count('', color='grey')

                            if cancel_order: break

                        if cancel_order: break
            
                        self.displayText('Alle Teile von Waage bitte in Beutel füllen \nund in Karton legen und dann Knopf drücken')
                        self.displayImage(BAG_IMG)
                        await buttonPressed()
                        await takePicture(cameraBox, f'{CAMERA_PICTURE_DIR}/AB{order_nr}-BE{bagNr}', crop=True)

            self.displayImage()
            self.displayText()

            if cancel_order: continue

            missingItemsFromOrder = getRemainingItemlistFromOrderNr(dbConnection, order_nr)
            if len(missingItemsFromOrder) > 0:
                sendEmail(*mailInformation, f'Auftrag: {order_nr} unvollständig.\nFehlende Artikel: {[item.number + ": " + item.name for item in missingItemsFromOrder]}')
                self.displayText('Auftrag unvollständig! \nBitte Karton wegstellen und später weiter bearbeiten. \nDie Stückzahlen im Karton wurden gespeichert. \nKnopf drücken um fortzufahren')
                await buttonPressed()  
            else:
                executeSetQuerry(dbConnection, QUERRY_UPDATE_ORDER_STATUS_DONE, order_nr)              

if __name__ == "__main__":
    asyncio.run(App().exec())