# Infrastructure and Production Notes

The Docker Compose stack is intended for local development and course
demonstration. A production deployment needs additional host hardening.

## Production recommendations

### DNS

Use an internal DNS service (for example BIND9) for names such as
`dashboard.firma.lan`, `shop.firma.lan`, `support.firma.lan` and
`cloud.firma.lan`, or replace them with real DNS records.

### Monitoring and centralized logging

Add Zabbix or another monitoring stack for CPU, memory, disk, MariaDB and NGINX
metrics. Forward container logs with syslog-ng or a similar collector and alert
on failures. These services are recommendations and are not part of the current
`docker-compose.yml`.

### SSH and firewall

- Use key-only SSH authentication and disable password login.
- Limit exposed ports to 80/443 through the reverse proxy, plus any management
  port restricted to an admin network or VPN.
- Keep MariaDB on the private Docker network; never publish port 3306.
- Enable UFW or firewalld rules that allow only required inbound traffic.

### Backups

Back up the named MariaDB and OwnCloud volumes regularly. Use `mysqldump` for
logical database backups, encrypt the copies and test restoring them on a
separate host. The local Compose file does not include an automated backup job.
