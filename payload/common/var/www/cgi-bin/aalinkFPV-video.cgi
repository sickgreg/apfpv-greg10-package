#!/bin/sh
echo "Content-type: application/json"
echo ""

ACTION=$(echo "$QUERY_STRING" | sed -n 's/^.*action=\([^&]*\).*$/\1/p')
RAW_MODE=$(echo "$QUERY_STRING" | sed -n 's/^.*mode=\([^&]*\).*$/\1/p')

# URL-decode function
urldecode() {
    # + → space, %XX → real char
    echo "$1" | sed 's/+/ /g;s/%/\\x/g' | xargs -0 printf "%b"
}

MODE=$(urldecode "$RAW_MODE")

send_cmd() {
    echo "$1" | nc -w 11 127.0.0.1 12355
}

case "$ACTION" in
  list)
    MODES=$(send_cmd get_all_video_modes)
    CURRENT=$(send_cmd get_current_video_mode)
    echo "{ \"modes\": [$(echo "$MODES" | sed 's/.*/"&"/' | paste -sd,)], \"current\": \"$CURRENT\" }"
    ;;
  set)
    if [ -n "$MODE" ]; then
        # Wrap in single quotes for backend parser
        printf "set_simple_video_mode '%s'\n" "$MODE" | nc -w 11 127.0.0.1 12355 >/dev/null
    fi
    echo "{ \"status\": \"ok\" }"
    ;;
esac
