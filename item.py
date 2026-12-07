import random
import pymssql
from typing import Any
from constants import *
from enum import Enum


def isNoneOrEmpty(var: Any) -> bool:
    return var is None or var == ''

class Item():
    def __init__(self, number: str, name: str, inMass: str, picturePath:str, amount:str, bagGroup:str) -> None:
        if isNoneOrEmpty(number): raise TypeError 
        if isNoneOrEmpty(name): raise TypeError
        #Mass can be None: handled later?
        #MPicturePath can be None: handled later? TODO?: -> Email?
        if isNoneOrEmpty(inMass): mass = 0.0
        else: mass = float(inMass)
        if isNoneOrEmpty(amount): raise TypeError
        #if isNoneOrEmpty(bagGroup): raise TypeError
        #TODO REMOVE
        if isNoneOrEmpty(bagGroup): bagGroup = 'KARTON'
        #TODO: MOVE validation in mainloop-> error handling

        self.number = number
        self.name: str = name
        self.mass: float = float(mass*1000) #Kg -> g
        self.picturePath: str = picturePath
        self.amount: int = int(amount)
        self.bagGroup: str = bagGroup

class Bag:
    def __init__(self, name: str, items: list[Item]) -> None:
        self.name = name
        self.items = items

    def __eq__(self, other):
        match other:
            case Bag():
                return self.name == other.name
            case str():
                return self.name == other

    def __hash__(self) -> int:
        return hash(self.name)

class Order:
    class Status(Enum):
        DONE = 'erledigt'
        INCOMPLETE = 'unvollständig'
        OPEN = ''

    number: int
    drawing_path: str
    items: list[Item]
    status: Status
    print_date: str

def getRemainingItemlistFromOrderNr(conn, ordernr: int) -> list[Item]:
    print(f'Database: getting itemlist for {ordernr}')
    with conn.cursor(as_dict=True) as cursor:
        cursor.execute(QUERRY_ITEMLIST_FROM_ORDERNR, ordernr)
        data = cursor.fetchall()

        itemlist = list()
        for item in data:
            itemlist.append(Item(item['number'], item['name'], item['mass'], item['picturePath'], item['amount'], item['bagGroup']))
        return itemlist   


#def seperateItemlistBySize(itemlist: list[Item]) -> tuple[list[Item], list[Item]]:
#    itemlistBig = list()
#    itemlistSmall = list()
#    for item in itemlist:
#        if item.bagGroup == LARGE_ITEM_BAGGROUP_NAME:
#            itemlistBig.append(item)
#        else:
#            itemlistSmall.append(item)
#    [print('Big: ', i.name) for i in itemlistBig]
#    [print('Small: ', i.name) for i in itemlistSmall]
#    return itemlistSmall, itemlistBig
#
#def seperateItemlistByBags(itemlist: list[Item]) -> dict[str, list[Item]]: #maybe set instead of list. Also maybe object bag?
#    bags = dict()
#    for item in itemlist:
#        if not item.bagGroup in bags.keys():
#            bags[item.bagGroup] = list()
#        bags[item.bagGroup].append(item)
#    [[print(k, i.name) for i in v] for k, v in bags.items()]
#    return bags

def seperateItemsByBagGroup(itemlist: list[Item]) -> tuple[list[Item], dict[str, list[Item]]]:
    bags = dict()
    bigItems = list()
    for item in itemlist: 
        match item.bagGroup:
            case 'KARTON': 
                bigItems.append(item)
            case 'SOLO':
                bags['SOLO-'+item.name] = [item]
            case bagGroup:
                if not bagGroup in bags:
                    bags[bagGroup] = list()
                bags[bagGroup].append(item)
    for bag in bags:
        bag.sort(key=lambda item: item.mass, reverse=True)

    [print(LARGE_ITEM_BAGGROUP_NAME, i.name) for i in bigItems]
    [[print(k, i.name) for i in v] for k, v in bags.items()]
    return bigItems, bags

        #if item.bagGroup == LARGE_ITEM_BAGGROUP_NAME:
        #    bigItems.append(item)
        #elif item.bagGroup == ALWAYS_EXTRA_BAG_NAME:
        #    bags['SOLO-'+item.name] = [item]
        #else:
        #    if not item.bagGroup in bags.keys():
        #        bags[item.bagGroup] = list()
        #    bags[item.bagGroup].append(item)


#def setOrderStatusInDB(conn, orderNr, workplaceId, orderStatus) -> None:
#    print(f'Database: setting status of {orderNr} on {workplaceId} to {orderStatus}')
#    with conn.cursor() as cursor:
#        cursor.execute(QUERRY_SET_ORDER_STATUS, orderNr, workplaceId, orderStatus)
#        #data = cursor.fetchall()
#



#def setOrderStatusToPending(conn, orderNr):
#    print(f'Database: setting {orderNr} to pending')
#
#def UpdateOrderStatusToDone(conn, orderNr):
#    print(f'Database: updating {orderNr} to done')
#
#def savePackedItemsForOrderToDB(conn, orderNr, itemlist: dict()) -> None:
#    for name, amount in itemlist.items():
#        print(f'Database: saving pasued order: {orderNr} item: {name} {amount}')
#
#def removeSavedPackedItemsFromDB(conn, orderNr) -> None:
#    print(f'Database: removing all saved packed items for order: {orderNr}')