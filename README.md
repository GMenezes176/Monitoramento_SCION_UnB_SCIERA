Monitoramento_SCION_UnB_SCIERA

Repositório com os arquivos de configuração e infraestrutura como código para implantação de um ambiente de observabilidade e telemetria voltado a nós da rede acadêmica SCIERA (baseada na arquitetura SCION), utilizando Prometheus e Grafana em contêineres Docker.

Visão Geral da Arquitetura

O sistema de monitoramento é dividido em duas camadas desacopladas, permitindo sua replicação tanto em implantação local unificada quanto em ambientes distribuídos:

Coleta e Exportação (Nó SCION): O script monitor_global.py lê os Sistemas Autônomos alvo em destinos.txt, executa scion showpaths e scion traceroute e expõe as métricas no formato OpenMetrics via HTTP na porta 8000, somando-se aos endpoints nativos dos serviços SCION (altere de acordo com a sua implementação no arquivo docker-compose.yml).

Armazenamento e Visualização (Docker): O Prometheus realiza a varredura (scrape) das métricas em séries temporais e o Grafana renderiza os painéis estatísticos, alertas proativos e o mapa geográfico (Geomap).

1. Pré-requisitos

Docker e Docker Compose instalados na máquina onde a stack de visualização será executada. Para instalar o Docker Desktop via terminal no Windows:

winget install Docker.DockerDesktop


Python 3 com a biblioteca prometheus_client no nó SCION onde o coletor será executado:

pip install prometheus_client


Conectividade de rede entre o contêiner do Prometheus e as portas de métricas do nó SCION (configurada em prometheus.yml).

2. Obtenção dos Arquivos no Nó SCION (monitor_global.py e destinos.txt)

Os arquivos do coletor ficam armazenados no diretório do projeto dentro da máquina do nó SCION. Caso precise copiá-los para uma estação local (para backup, auditoria ou atualização deste repositório), utilize o scp substituindo os campos entre <> pelas credenciais do seu ambiente:

3. Passo a Passo de Execução

[1] Subir a Stack de Monitoramento (Prometheus e Grafana)

Navegue até o diretório que contém o arquivo docker-compose.yml e inicie os contêineres em segundo plano:

docker compose up -d


[2] Iniciar o Coletor de Métricas (Nó SCION)

Na máquina que hospeda o nó SCION, acesse o diretório do projeto, ative o ambiente virtual Python e inicie o script em segundo plano (importar arquivos monitor_global.py e destinos.txt):

cd ~/SUA_PASTA/
source monitoramento/bin/activate
nohup python3 monitor_global.py > monitor_global.log 2>&1 &


4. Acesso às Interfaces Web

Grafana: http://localhost:3000

Usuário: admin

Senha: admin (recomenda-se alterar a senha padrão no primeiro acesso)

Configuração pós-deploy: importe os arquivos .json dos dashboards e certifique-se de que o plugin TestData DB esteja habilitado para a renderização das coordenadas geográficas no painel Geomap.

Prometheus: http://localhost:9090

Utilize a aba Status > Targets para validar a comunicação com as portas do nó SCION e a aba Alerts para acompanhar as regras de alert_rules.yml.

5. Manutenção e Encerramento

No Nó SCION (Coletor Python)

Verificar se o script está em execução:

ps aux | grep monitor_global.py


Acompanhar os logs em tempo real:

tail -f ~/SCION/TCC_CAIO_GABRIEL_MONITORAMENTO/monitor_global.log


Encerrar a execução do script:

pkill -f monitor_global.py


Desativar o ambiente virtual Python:

deactivate


No Ambiente Docker (Prometheus e Grafana)

Encerrar os contêineres mantendo os dados históricos:

docker compose down
