import win32print
from win32printing import Printer
import win32ui
from PIL import Image, ImageWin

def printImage(file_name: str) -> None:
    try:
        PHYSICALWIDTH = 110
        PHYSICALHEIGHT = 111

        printer_name = win32print.GetDefaultPrinter ()

        hDC = win32ui.CreateDC ()
        if hDC is None: return
        hDC.CreatePrinterDC (printer_name)
        printer_size = hDC.GetDeviceCaps (PHYSICALWIDTH), hDC.GetDeviceCaps (PHYSICALHEIGHT)

        bmp = Image.open (file_name)
        #if bmp.size[0] < bmp.size[1]:
        #  bmp = bmp.rotate (90)

        hDC.StartDoc (file_name)
        hDC.StartPage ()

        dib = ImageWin.Dib (bmp)
        dib.draw (hDC.GetHandleOutput (), (0,0,printer_size[0],printer_size[1]))

        hDC.EndPage ()
        hDC.EndDoc ()
        hDC.DeleteDC ()
    except Exception as e:
        print(f'Printer: Image not printed {e}')

def printText(text: list[str]) -> None:
    font = {
    "height": 20,
    }

    try:
        with Printer(linegap=4) as printer:
            for line in text:
                printer.text(line, font_config=font)
    except Exception as e:
        print(f'Printer: text not printed {e}')