import winreg
#connecting to key in registry
def get_local_regvars(dir) -> dict[str, str]:
   access_registry = winreg.ConnectRegistry(None,winreg.HKEY_LOCAL_MACHINE)

   access_key = winreg.OpenKey(access_registry, dir)
   #accessing the key to open the registry directories under
   all = dict()
   for n in range(200):
      try:
         key, value, _ =winreg.EnumValue(access_key,n)
         all[key] = value
      except:
         break
   access_key.Close()
   return all



# importing required module
#import winreg as wrg
#  
## Store location of HKEY_CURRENT_USER
#location = wrg.HKEY_LOCAL_MACHINE
#  
## Storing path in soft
#soft = wrg.OpenKeyEx(location,r"SOFTWARE\\RegVarsWehrsdorf\\")
#  
## reading values in value_1 and value_2
#value_1, _ = wrg.QueryValueEx(soft,"DOCDIR2")
#value_2, _ = wrg.QueryValueEx(soft,"WV_Drucker")
#  
## Closing folder
#if soft:
#    wrg.CloseKey(soft)
#  
#
#
#if (v := get_value()) is not None:
#    x = v
#
## Printing values
#print(value_1)
#print(value_2)