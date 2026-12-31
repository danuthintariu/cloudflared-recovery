# Cloudflared Recovery

Monitorizează și recuperează aplicația Cloudflared oprită prin Home Assistant Supervisor, fără verificarea domeniului public.

[English](README.md) · [Changelog](CHANGELOG.md)

## Instalare

Necesită Home Assistant **2026.3 sau mai nou**, Supervisor și aplicația Cloudflared instalată.

- **Marketplace:** adaugă repository-ul ca integrare personalizată, instalează-l, apoi adaugă Cloudflared Recovery în Settings → Devices & services.
- **Manual:** copiază numai `custom_components/cloudflared_recovery` în folderul `custom_components` din HA, repornește HA și adaugă integrarea.

La actualizare păstrează integrarea existentă pentru a conserva setările și ID-urile entităților. Dezactivează vechea automatizare YAML, dacă există.

## Senzori

Aceste ID-uri în engleză sunt cele propuse pentru instalări noi. ID-urile existente și denumirile personalizate sunt păstrate. Home Assistant poate adăuga un sufix pentru a evita conflictele.

| Entitate | Entity ID implicit | Descriere |
| --- | --- | --- |
| Starea aplicației Cloudflared | `sensor.cloudflared_recovery_status` | Starea aplicației raportată de Supervisor. |
| Internet gazdă | `binary_sensor.cloudflared_recovery_host_internet` | Conectivitatea la internet raportată de gazdă. |
| Internet Supervisor | `binary_sensor.cloudflared_recovery_supervisor_internet` | Conectivitatea raportată de Supervisor. |
| Ultima verificare | `sensor.cloudflared_recovery_last_check` | Momentul ultimei verificări reușite. |
| Următoarea verificare estimată | `sensor.cloudflared_recovery_next_check` | Momentul estimat al următoarei verificări programate. |
| Stare recuperare | `sensor.cloudflared_recovery_state` | Starea recuperării sau motivul pentru care așteaptă. |
| Încercări de pornire în incidentul curent | `sensor.cloudflared_recovery_start_requests` | Numărul solicitărilor de pornire din incidentul curent. |
| Reporniri solicitate în incidentul curent | `sensor.cloudflared_recovery_host_reboot_requests` | Numărul solicitărilor de repornire a gazdei din incidentul curent (0 sau 1). |

## Controale

| Entitate | Entity ID implicit | Descriere |
| --- | --- | --- |
| Recuperare automată | `switch.cloudflared_recovery_enabled` | Activează sau dezactivează recuperarea. |
| Notificări de recuperare | `switch.cloudflared_recovery_notifications` | Activează sau dezactivează rapoartele incidentelor. |
| Verifică starea Cloudflared | `button.cloudflared_recovery_check_status` | Verificare imediată, cu regulile normale de protecție. |
| Trimite notificare de test | `button.cloudflared_recovery_test_notification` | Testează serviciul ales fără a declanșa recuperarea. |

## Configurare

| Opțiune | Implicit | Descriere |
| --- | --- | --- |
| Interval de verificare | 10 min | Frecvența verificărilor prin Supervisor. |
| Interval de încercare a pornirii | 30 min | Așteptarea înaintea pornirii și între încercări. |
| Întârziere repornire gazdă | 24 h | Întârzierea înaintea unei singure reporniri permise. |
| Recuperare automată | Dezactivată | Permite acțiunile de recuperare. |
| Permite repornirea gazdei | Activată | Permite o repornire per incident dacă recuperarea este activată. |
| Notificări de recuperare | Dezactivate | Trimite raportul la recuperare. |
| Serviciu de notificare | Niciunul | Destinația rapoartelor și testelor. |
| Limba entităților și notificărilor | Sistem | Limba serverului, engleză sau română. |

## Cum funcționează recuperarea

1. Aplicația este verificată la intervalul configurat.
2. Dacă este oprită și internetul gazdei este confirmat, se solicită pornirea după intervalul de încercare.
3. Dacă internetul nu este confirmat, integrarea așteaptă.
4. După perioada configurată de indisponibilitate observată cu internet, poate solicita o singură repornire a gazdei, dacă este permisă.
5. La recuperare, notificarea opțională raportează durata incidentului și numărul solicitărilor.

Repornirea afectează **întreaga gazdă Home Assistant**. Dezactivează recuperarea automată înainte de mentenanță. O aplicație pornită nu garantează funcționarea tunelului sau a domeniului public.

## Licență

[MIT](LICENSE)
