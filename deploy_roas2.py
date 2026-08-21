from netmiko import ConnectHandler

# --- DEVICE CONNECTION DETAILS ---
router_device = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.75.128",
    "port": 32769,  # Cisco-Router Telnet port
    "username": "admin",
    "password": "password",
    "secret": "password",  # Privilege escalation secret
    "fast_cli": False,
}

switch_device = {
    "device_type": "cisco_ios_telnet",
    "host": "192.168.75.128",
    "port": 32770,  # Cisco-Switch Telnet port
    "username": "admin",
    "password": "password",
    "secret": "password",  # Privilege escalation secret
    "fast_cli": False,
}

# --- BASE INTERFACE SETUP & SPEED/DUPLEX FIXES ---
router_commands = [
    "interface FastEthernet0/0",
    "speed 100",
    "duplex full",
    "no shutdown",
]

switch_commands = [
    "interface FastEthernet1/0",
    "speed 100",
    "duplex full",
    "switchport trunk encapsulation dot1q",
    "switchport mode trunk",
    "exit",
]

# --- GENERATE 26 VLANS (10-35) AND SUBINTERFACES ---
for vlan_id in range(10, 36):
    # Switch Commands
    switch_commands.extend([f"vlan {vlan_id}", f" name VLAN_{vlan_id}"])

    # Router Commands
    router_commands.extend(
        [
            f"interface FastEthernet0/0.{vlan_id}",
            f"encapsulation dot1Q {vlan_id}",
            f"ip address 192.168.{vlan_id}.1 255.255.255.0",
        ]
    )

# --- EXECUTE CONFIGURATIONS ---
try:
    print("Connecting to Cisco-Router...")
    with ConnectHandler(**router_device) as rtr_conn:
        rtr_conn.enable()  # Ensures transition from '>' to '#'
        print("Deploying Router-on-a-Stick subinterfaces...")
        rtr_output = rtr_conn.send_config_set(
            router_commands, cmd_verify=False
        )
        print("Router configured successfully!")

    print("\nConnecting to Cisco-Switch...")
    with ConnectHandler(**switch_device) as sw_conn:
        sw_conn.enable()  # Ensures transition from '>' to '#'
        print("Deploying VLANs 10-35 and Trunking...")
        sw_output = sw_conn.send_config_set(
            switch_commands, cmd_verify=False
        )
        print("Switch configured successfully!")

except Exception as e:
    print(f"\nDeployment failed: {e}")