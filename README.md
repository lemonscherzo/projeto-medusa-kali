# Auditoria de Credenciais e Simulação de Força Bruta com Kali Linux e Medusa

## Objetivo do Projeto
Este repositório documenta um laboratório controlado de segurança ofensiva e defensiva focado em testes de autenticação nos serviços **FTP**, **HTTP (Formulário Web)** e **SMB**. O objetivo é demonstrar o funcionamento prático de ataques de força bruta (*brute force*) e *password spraying* utilizando a ferramenta **Medusa** no **Kali Linux**, além de propor controles de mitigação aplicáveis em ambientes reais.

> **Aviso Legal:** Todos os testes e comandos documentados neste projeto foram executados exclusivamente em ambiente local e controlado (`127.0.0.1`) para fins educacionais e de auditoria autorizada.

---

## Estrutura do Repositório
```text
├── projeto-medusa/
│   ├── images/
│   │   ├── ftp-medusa.png
│   │   ├── smb-medusa.png
│   │   └── web-medusa.png
│   ├── wordlists/
│   │   ├── passwords.txt
│   │   └── users.txt
│   └── login.py
└── README.md
```
---

## Anatomia da Ferramenta: Medusa
O **Medusa** é uma ferramenta modular de auditoria de login paralelo via linha de comando que testa combinações de credenciais contra serviços de rede utilizando múltiplas *threads* simultâneas.

| Flag | Significado Técnico | Função no Comando |
| :--- | :--- | :--- |
| `-h` | *Host* | Define o endereço IP do alvo. |
| `-n` | *Port Number* | Especifica uma porta personalizada quando o serviço não roda na porta padrão. |
| `-u` / `-U` | *User* / *Users file* | Define um único usuário (`-u`) ou um arquivo de lista de usuários (`-U`). |
| `-p` / `-P` | *Password* / *Passwords file* | Define uma única senha (`-p`) ou um arquivo de lista de senhas (`-P`). |
| `-M` | *Module* | Carrega o módulo do protocolo alvo (`ftp`, `web-form`, `smbnt`). |
| `-m` | *Module parameter* | Passa parâmetros específicos exigidos pelo módulo escolhido. |
| `-t` | *Threads* | Define o número de conexões simultâneas em paralelo. |
| `-f` | *Found* | Interrompe o ataque imediatamente após encontrar o primeiro par válido. |

---

## Cenários Executados no Laboratório

### 1. Força Bruta em Serviço FTP
Para simular um servidor FTP vulnerável sem bloqueio de tentativas, foi iniciado um servidor local em Python (`pyftpdlib`) na porta `2121` aceitando as credenciais `ankaa:Pastel`.

**Comando executado:**
```bash
medusa -h 127.0.0.1 -n 2121 -U wordlists/users.txt -P wordlists/passwords.txt -M ftp -t 4 -f
```

* **Resultado:** O Medusa testou as combinações em paralelo e identificou a credencial válida (`User: ankaa Password: Pastel [SUCCESS]`).

![Resultado FTP Medusa](projeto-medusa/images/ftp-medusa.png)

---

### 2. Automação de Tentativas em Formulário Web (Simulação DVWA)
Para simular a rota de autenticação de uma aplicação web vulnerável (como o DVWA) sem proteção contra automação, foi desenvolvido o endpoint `login.py` utilizando **Flask** na porta `8080`, que recebe requisições `POST` nos campos `username` e `password`.

**Comando executado:**
```bash
medusa -h 127.0.0.1 -n 8080 -u ankaa -P wordlists/passwords.txt -M web-form -m FORM:"/login" -m DENY-SIGNAL:"Login failed" -m FORM-DATA:"post?username=&password=" -f
* **`DENY-SIGNAL`:** Instrui o Medusa a reconhecer a string `"Login failed"` como resposta de erro, identificando sucesso assim que o servidor retorna `"Welcome to DVWA"`.
```

![Resultado Web Form Medusa](projeto-medusa/images/web-medusa.png)

---

### 3. Password Spraying e Enumeração em SMB
Diferente da força bruta tradicional, o **Password Spraying** testa **uma única senha comum** (`Pastel`) contra **uma lista de múltiplos usuários**, técnica utilizada para contornar políticas de bloqueio de conta (*Account Lockout*).

**1. Enumeração anônima prévia com `smbclient`:**
```bash
smbclient -L //127.0.0.1 -N
```
* Permitiu listar os compartilhamentos expostos (`print$`, `IPC$`, `nobody`) antes da tentativa de autenticação.

**2. Execução do Password Spraying com Medusa:**
```bash
medusa -h 127.0.0.1 -U wordlists/users.txt -p Pastel -M smbnt -t 2
```
* **Observação Técnica:** Versões modernas do Samba desativam por padrão os protocolos legados **SMBv1 (`NT1`)** e **NTLMv1**. Para simular um ambiente legado vulnerável (como o Metasploitable 2), foi necessário habilitar temporariamente `server min protocol = NT1` e `ntlm auth = yes` no `smb.conf`, restaurando a configuração segura ao término do teste. Além disso, contas inexistentes foram mapeadas como *Guest* pelo Samba, enquanto a conta real `ankaa` autenticou diretamente com `Pastel`.

![Resultado SMB Medusa](projeto-medusa/images/smb-medusa.png)

---

## Medidas de Mitigação e Defesa

1. **Política de Bloqueio de Conta (*Account Lockout*):** Bloquear temporariamente contas após 3 a 5 tentativas falhas consecutivas.
2. **Limitação de Taxa (*Rate Limiting*):** Aplicar atraso progressivo entre falhas de login e limitar requisições por IP via WAF ou servidor web.
3. **Autenticação Multifator (MFA):** Exigir um segundo fator de validação para impedir acesso mesmo diante de senhas descobertas.
4. **Desativação de Protocolos Legados:** Manter **SMBv1**, **NTLMv1** e **FTP** puro desativados, substituindo transferências de arquivos por **SFTP** com chaves criptográficas.
5. **Monitoramento de Logs (SIEM):** Configurar alertas para múltiplos eventos consecutivos de falha de autenticação originados de um mesmo IP.

---

## Créditos e Metodologia de Estudo
Este laboratório foi executado, validado e documentado em ambiente local com apoio do **Google Gemini** para revisão de conceitos, diagnóstico de compatibilidade de protocolos (SMBv1/NTLMv1) e estruturação da documentação.
