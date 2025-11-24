import firebase_admin
from firebase_admin import credentials, db
from chip_tool import run_chip_tool
import time
from datetime import datetime

NODE_ID = "0x7283"

def delete_command(command_id):
    db.reference(f'commands/{command_id}').delete()

def led_gpio(status: bool, ep_id: int) :
    chip_tool_cmd = f'chip-tool onoff {"on" if status else "off"} {NODE_ID} {ep_id}'
    try:
        _ = run_chip_tool(chip_tool_cmd) 
        return True
    except RuntimeError as e:
        print(f"[LED] chip-tool failed: {e}")
        return False
    
def pump_gpio(amount: int) :
    chip_tool_cmd = f'chip-tool onoff on {NODE_ID} 3'
    run_chip_tool(chip_tool_cmd)
    time.sleep(amount*0.04)
    chip_tool_cmd = f'chip-tool onoff off {NODE_ID} 3'
    try:
        _ = run_chip_tool(chip_tool_cmd) 
        return True
    except RuntimeError as e:
        print(f"[pump] chip-tool failed: {e}")
        return False
    
def time_condition(start:int , end:int) :
    now = datetime.now()
    now_time = now.hour*100 + now.minute

    if start < now_time and now_time < end :
        return True


def manual_mode():
    commands = db.reference('commands').get()
    if not commands:
        return
    for cmd_id, cmd in commands.items():
        cmd_type = cmd.get('type')
        print(f"cmd type : {cmd_type} ")

        if cmd_type == "led_control" :
            status = bool(cmd.get('status', False))
            if led_gpio(status, 1) :
                delete_command(cmd_id)

        elif cmd_type == "heat_led_control" :
            status = bool(cmd.get('status', False))
            if led_gpio(status, 2) :
                delete_command(cmd_id)

        elif cmd_type == "pump_activate" :
            amount = int(cmd.get('amount',0))
            if pump_gpio(amount) :
                delete_command(cmd_id)

def auto_mode():
    rules = db.reference('automationRules').get() or {}
    plant_data = db.reference('plant_data').get() or {}

    if not rules or not plant_data:
        return 

    for rule_id, rule in rules.items() :
        sensor_type = rule.get('sensorType')
        threshold = rule.get('threshold')
        condition = rule.get('condition')
        action = rule.get('action')
        is_active = rule.get('isActive',False)
        start_time = rule.get('startTime',0000)
        end_time = rule.get('endTime',2400)

        if not is_active :
            continue

        if not time_condition(start_time, end_time) :
            continue
        
        sensor_value = plant_data.get(sensor_type)
        condition_flag = (condition == 'below' and sensor_value < threshold) or \
                        (condition == 'above' and sensor_value > threshold)
        if condition_flag :
            if action == 'led_on':
                led_gpio(True,1)
            elif action == 'led_off':
                led_gpio(False,1)
            elif action == 'heat_led_on' :
                led_gpio(True,2)
            elif action == 'heat_led_off' :
                led_gpio(False,2)
            elif action == 'pump_on' :
                amount = int(rule.get('actionValue'))
                pump_gpio(amount)
                

