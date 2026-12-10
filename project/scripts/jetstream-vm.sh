#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 7 ]]; then
    echo "Usage: $0 NAME IMAGE FLAVOR NETWORK KEYPAIR SSH_SECURITY_GROUP FLOATING_IP" >&2
    exit 2
fi
name=$1
if [[ ! $name =~ ^[A-Za-z0-9_-]+$ ]]; then
    echo "Use letters, numbers, hyphens, or underscores in the VM name." >&2
    exit 2
fi
image=$2
flavor=$3
network=$4
key=$5
group=$6
ip=$7
cloud=${OPENSTACK_BIN:-openstack}
export OS_CLOUD=${OS_CLOUD:-jetstream}

# Validate the selected allocation resources before creating a server.
"$cloud" image show "$image" -f value -c id >/dev/null
"$cloud" flavor show "$flavor" -f value -c id >/dev/null
"$cloud" network show "$network" -f value -c id >/dev/null
"$cloud" keypair show "$key" -f value -c name >/dev/null
"$cloud" security group show "$group" -f table -c name -c rules
port=$("$cloud" floating ip show "$ip" -f value -c port_id)
if [[ -n $port && $port != None ]]; then
    echo "Choose an unassociated floating IP from this allocation." >&2
    exit 1
fi
existing=$("$cloud" server list --name "^$name$" -f value -c ID)
if [[ -n $existing ]]; then
    echo "A server with this name already exists. Inspect it before provisioning again." >&2
    exit 1
fi

id=$("$cloud" server create --image "$image" --flavor "$flavor" \
    --network "$network" --keypair "$key" --security-group "$group" \
    "$name" -f value -c id)
echo "Created server $id. Waiting for ACTIVE."
for attempt in {1..120}; do
    status=$("$cloud" server show "$id" -f value -c status)
    case $status in
        ACTIVE)
            "$cloud" server add floating ip "$id" "$ip"
            printf 'SSH target: ubuntu@%s\n' "$ip"
            exit 0
            ;;
        ERROR) break ;;
    esac
    sleep 5
done
echo "Server $id finished waiting in status $status. Inspect it in OpenStack." >&2
exit 1
