#!/bin/sh
echo "Content-type: application/json"
echo ""

ACTION=$(echo "$QUERY_STRING" | sed -n 's/^.*action=\([^&]*\).*$/\1/p')
CHANNEL=$(echo "$QUERY_STRING" | sed -n 's/^.*channel=\([^&]*\).*$/\1/p')

send_cmd() {
    echo "$1" | nc -w 11 127.0.0.1 12355
}

case "$ACTION" in
  list)
    CHANS=$(send_cmd get_all_ap_channels)
    CURRENT=$(send_cmd get_current_ap_channel)
    echo "{ \"channels\": [$(echo "$CHANS" | sed 's/.*/"&"/' | paste -sd,)], \"current\": \"$CURRENT\" }"
    ;;
  set)
    [ -n "$CHANNEL" ] && send_cmd "set_ap_channel $CHANNEL" >/dev/null
    echo "{ \"status\": \"ok\" }"
    ;;
esac
