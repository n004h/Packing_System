import cv2
import asyncio
import time

def getCameraConnection(cameraId):
    cam = cv2.VideoCapture(cameraId, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    return cam

async def takePicture(camera, path: str, crop=False) -> None:
    #camera = cv2.VideoCapture(cameraId, cv2.CAP_DSHOW)
    #camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    #camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    

    if not camera.isOpened(): 
        print(f'Camera: error: cant be opend. {camera}, {path}')
        return

    _r, _i = camera.read() #TODO: ???
    await asyncio.sleep(0.1)
    result, image = camera.read()
    #camera.release()

    if not result: 
        print(f'Camera: error: no result. {camera}, {path}')
        return
    
    if crop:
        h, w, _c = image.shape
        image = image[0:int((h/3)*2) , 0:w] #Crop to upper 2/3

    cv2.imwrite(path + '.jpg', image)
    print(f'Picture taken with {camera} and saved to: {path}.jpg')
    

#def takePicture(camera, path: str) -> None:
#    if not camera.isOpened(): 
#        print(f'Camera: error: cant be opend. {camera}, {path}')
#        return
#
#    #_r, _i = camera.read() #TODO: ???
#    result, image = camera.read()
#    if not result: 
#        print(f'Camera: error: no result. {camera}, {path}')
#        return
#    
#    cv2.imwrite(path + '.jpg', image)
#    print(f'Picture taken with {camera} and saved to: {path}.jpg')    
#async def motionDetected() -> None: #(webcam: Webcam)
#    while 1:
#        await asyncio.sleep(.1)
#        pass
    #eventDetected = asyncio.Event()
    #start Tread and pass event
    #await eventDetected.wait()
    #eventDetected.clear()

    #class MotionDetected():
    #    "Indicates Motion detected"
    #    pass
    #return MotionDetected

    #class Result():
    #    def __init__(self, text) -> None:
    #        self.text = text
    #return Result().Ok()
    

#async def scaleWeightChanged() -> float:
#    while 1:
#        await asyncio.sleep(.1)
#        pass

