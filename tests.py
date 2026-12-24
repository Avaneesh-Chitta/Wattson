import pandapower as pp
from pandapower.networks import case33bw

def pandapowwer(bus: int ) -> float:
    """Pandapower tool to access IEEE 33 bus network"""
    net = case33bw()
    bus_idx = int(bus)
    print(bus_idx)
    pp.runpp(net)
    print(net.res_bus.index)
    if bus_idx not in net.res_bus.index:
        raise ValueError(f"Bus {bus_idx} not found in net.res_bus.index")
    return float(net.res_bus.loc[bus_idx, "vm_pu"])


print(pandapowwer(18))