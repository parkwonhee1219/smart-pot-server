import time
import gpio
import firebase_admin
from firebase_admin import credentials, db

CERT_PATH = "/home/pwh1219/Project/smart_pot_ver2/smart-plant-app-1-firebase-adminsdk-fbsvc-bbc177e4a1.json"
DB_URL    = "https://smart-plant-app-1-default-rtdb.asia-southeast1.firebasedatabase.app/"

def init_firebase():
    try:
        firebase_admin.get_app()
    except ValueError:
        cred = credentials.Certificate(CERT_PATH)
        firebase_admin.initialize_app(cred, {"databaseURL": DB_URL})

def get_mode() :
    settings = db.reference('settings').get() or {}
    mode = settings.get('autoMode', True)  # default True
    print(f'mode :{mode}')
    return mode


def main_loop():
    
    try:
        init_firebase()
        while True:
            print("\n\n=====mode=====")
            mode = get_mode()
            print(mode)
            if mode :
                print("!!!auto mode!!!")
                gpio.auto_mode()
            else :
                print("!!!manual mode!!!")
                gpio.manual_mode()

            time.sleep(1)
                      
    except KeyboardInterrupt:
        print("bye")


if __name__ == "__main__":
    main_loop()
