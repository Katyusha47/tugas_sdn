from mininet.net import Mininet
from mininet.node import Node
from mininet.cli import CLI
from mininet.log import setLogLevel, info


class LinuxRouter(Node):
    
    def config(self, **params):
        super(LinuxRouter, self).config(**params)
        self.cmd('sysctl -w net.ipv4.ip_forward=1')
    
    def terminate(self):
        self.cmd('sysctl -w net.ipv4.ip_forward=0')
        super(LinuxRouter, self).terminate()


def createTopology():
    
    net = Mininet()
    
    info('*** Menambahkan router\n')
    r1 = net.addHost('R1', cls=LinuxRouter, ip=None)
    r2 = net.addHost('R2', cls=LinuxRouter, ip=None)
    r3 = net.addHost('R3', cls=LinuxRouter, ip=None)
    
    info('*** Menambahkan host\n')
    h1 = net.addHost('h1', ip='10.0.0.2/24', defaultRoute='via 10.0.0.1')
    h2 = net.addHost('h2', ip='10.0.2.2/24', defaultRoute='via 10.0.2.1')
    h3 = net.addHost('h3', ip='10.0.4.2/24', defaultRoute='via 10.0.4.1')
    
    info('*** Membuat link\n')
    net.addLink(h1, r1, 
                intfName2='eth0',
                params2={'ip': '10.0.0.1/24'})
    
    net.addLink(r1, r2,
                intfName1='eth1', intfName2='eth1',
                params1={'ip': '10.0.1.1/30'},
                params2={'ip': '10.0.1.2/30'})
    
    net.addLink(r2, h2,
                intfName1='eth2',
                params1={'ip': '10.0.2.1/24'})
    
    net.addLink(r2, r3,
                intfName1='eth0', intfName2='eth1',
                params1={'ip': '10.0.3.1/30'},
                params2={'ip': '10.0.3.2/30'})
    
    net.addLink(r3, h3,
                intfName1='eth0',
                params1={'ip': '10.0.4.1/24'})
    
    info('*** Starting network\n')
    net.start()
    
    info('*** Konfigurasi routing\n')
    
    r1.cmd('ip route add 10.0.2.0/24 via 10.0.1.2')
    r1.cmd('ip route add 10.0.3.0/30 via 10.0.1.2')
    r1.cmd('ip route add 10.0.4.0/24 via 10.0.1.2')
    
    r2.cmd('ip route add 10.0.0.0/24 via 10.0.1.1')
    r2.cmd('ip route add 10.0.4.0/24 via 10.0.3.2')
    
    r3.cmd('ip route add 10.0.0.0/24 via 10.0.3.1')
    r3.cmd('ip route add 10.0.1.0/30 via 10.0.3.1')
    r3.cmd('ip route add 10.0.2.0/24 via 10.0.3.1')
    
    info('*** Menampilkan konfigurasi interface (ifconfig)\n')
    for host in [r1, r2, r3, h1, h2, h3]:
        info(f'\n=== {host.name} ===\n')
        info(host.cmd('ifconfig'))
    
    info('\n*** Topologi berhasil dibuat!\n')
    info('*** Gunakan perintah berikut untuk testing:\n')
    info('    h1 ping h2\n')
    info('    h1 ping h3\n')
    info('    pingall\n\n')
    
    CLI(net)
    
    info('*** Stopping network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    createTopology()
