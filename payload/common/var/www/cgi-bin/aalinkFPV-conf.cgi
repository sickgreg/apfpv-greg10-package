#!/bin/sh
echo "Content-type: application/json"
echo ""

CONF="/etc/aalink.conf"

# Extract params
MODULE=$(echo "$QUERY_STRING" | sed -n 's/^.*module=\([^&]*\).*$/\1/p')
ACTION=$(echo "$QUERY_STRING" | sed -n 's/^.*action=\([^&]*\).*$/\1/p')
VALUE=$(echo "$QUERY_STRING" | sed -n 's/^.*value=\([^&]*\).*$/\1/p')

get_cards_for_prefix() {
  _mcs_prefix="$1"
  grep -E "^${_mcs_prefix}_[A-Z]{2}=" "$CONF" 2>/dev/null \
    | sed -E "s/^${_mcs_prefix}_([A-Z]{2})=.*/\1/" \
    | sort -u
}

emit_mcs_json() {
  _mcs_prefix="$1"
  _mcs_default="$2"
  _mcs_cards=$(get_cards_for_prefix "$_mcs_prefix")
  [ -z "$_mcs_cards" ] && _mcs_cards="EU AU BU CU"

  _mcs_first=1
  printf "{"
  for _mcs_card in $_mcs_cards; do
    _mcs_val=$(grep -E "^${_mcs_prefix}_${_mcs_card}=" "$CONF" 2>/dev/null | cut -d= -f2 | tail -n1)
    [ -z "$_mcs_val" ] && _mcs_val="$_mcs_default"
    [ "$_mcs_first" -eq 0 ] && printf ","
    printf "\"%s\":%s" "$_mcs_card" "$_mcs_val"
    _mcs_first=0
  done
  printf "}\n"
}

set_mcs_all_cards() {
  _mcs_prefix="$1"
  _mcs_value="$2"
  _mcs_cards=$(get_cards_for_prefix "$_mcs_prefix")
  [ -z "$_mcs_cards" ] && _mcs_cards="EU AU BU CU"

  for _mcs_card in $_mcs_cards; do
    if grep -q "^${_mcs_prefix}_${_mcs_card}=" "$CONF" 2>/dev/null; then
      sed -i "s/^${_mcs_prefix}_${_mcs_card}=.*/${_mcs_prefix}_${_mcs_card}=${_mcs_value}/" "$CONF"
    else
      echo "${_mcs_prefix}_${_mcs_card}=${_mcs_value}" >> "$CONF"
    fi
  done
}

case "$MODULE" in

  focusmode)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^SIMPLE_ROIQP=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=0
        if [ "$CUR" = "-17" ]; then
          echo "{\"enabled\":true,\"value\":$CUR}"
        else
          echo "{\"enabled\":false,\"value\":$CUR}"
        fi
        ;;
      set)
        if [ "$VALUE" = "true" ] || [ "$VALUE" = "-17" ]; then
          NEW=-17
        elif [ "$VALUE" = "false" ] || [ "$VALUE" = "0" ]; then
          NEW=0
        else
          echo "{\"error\":\"Invalid value (true|false)\"}"
          exit 0
        fi

        if grep -q '^SIMPLE_ROIQP=' "$CONF" 2>/dev/null; then
          sed -i "s/^SIMPLE_ROIQP=.*/SIMPLE_ROIQP=$NEW/" "$CONF"
        else
          echo "SIMPLE_ROIQP=$NEW" >> "$CONF"
        fi
        kill -SIGHUP $(pidof aalink) 2>/dev/null

        if [ "$NEW" = "-17" ]; then
          echo "{\"status\":\"ok\",\"enabled\":true,\"value\":$NEW}"
        else
          echo "{\"status\":\"ok\",\"enabled\":false,\"value\":$NEW}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  mcsshift)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^THRESH_SHIFT=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=0
        echo "{\"mcsShift\":$CUR}"
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^-?[0-9]+$' && [ "$VALUE" -ge -50 ] && [ "$VALUE" -le 50 ]; then
          if grep -q '^THRESH_SHIFT=' "$CONF" 2>/dev/null; then
            sed -i "s/^THRESH_SHIFT=.*/THRESH_SHIFT=$VALUE/" "$CONF"
          else
            echo "THRESH_SHIFT=$VALUE" >> "$CONF"
          fi
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"mcsShift\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (-50 to 50)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  temp)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^HIGH_TEMP=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=95
        echo "{\"highTemp\":$CUR}"
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-9]+$' && [ "$VALUE" -ge 70 ] && [ "$VALUE" -le 100 ]; then
          if grep -q '^HIGH_TEMP=' "$CONF" 2>/dev/null; then
            sed -i "s/^HIGH_TEMP=.*/HIGH_TEMP=$VALUE/" "$CONF"
          else
            echo "HIGH_TEMP=$VALUE" >> "$CONF"
          fi
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"highTemp\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (70–100)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  throughput)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^THROUGHPUT_PCT=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=50
        echo "{\"throughput\":$CUR}"
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-9]+$' && [ "$VALUE" -ge 10 ] && [ "$VALUE" -le 100 ]; then
          if grep -q '^THROUGHPUT_PCT=' "$CONF" 2>/dev/null; then
            sed -i "s/^THROUGHPUT_PCT=.*/THROUGHPUT_PCT=$VALUE/" "$CONF"
          else
            echo "THROUGHPUT_PCT=$VALUE" >> "$CONF"
          fi
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"throughput\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (10–100)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  osdscale)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^OSD_SCALE=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=1.0
        echo "{\"osdScale\":$CUR}"
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-9]+(\.[0-9]+)?$'; then
          VALID=$(awk -v v="$VALUE" 'BEGIN{ if (v>=0.2 && v<=2.0) print 1; else print 0 }')
          if [ "$VALID" -eq 1 ]; then
            if grep -q '^OSD_SCALE=' "$CONF" 2>/dev/null; then
              sed -i "s/^OSD_SCALE=.*/OSD_SCALE=$VALUE/" "$CONF"
            else
              echo "OSD_SCALE=$VALUE" >> "$CONF"
            fi
            kill -SIGHUP $(pidof aalink) 2>/dev/null
            echo "{\"status\":\"ok\",\"osdScale\":$VALUE}"
          else
            echo "{\"error\":\"Invalid value (0.2–2.0)\"}"
          fi
        else
          echo "{\"error\":\"Invalid float value\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  mcssource)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^MCS_SOURCE=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR="lowest"
        echo "{\"mcsSource\":\"$CUR\"}"
        ;;
      set)
        if [ "$VALUE" = "lowest" ] || [ "$VALUE" = "downlink" ]; then
          if grep -q '^MCS_SOURCE=' "$CONF" 2>/dev/null; then
            sed -i "s/^MCS_SOURCE=.*/MCS_SOURCE=$VALUE/" "$CONF"
          else
            echo "MCS_SOURCE=$VALUE" >> "$CONF"
          fi
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"mcsSource\":\"$VALUE\"}"
        else
          echo "{\"error\":\"Invalid value (lowest|downlink)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  txPower)
    case "$ACTION" in
      get)
        CUR=$(grep -E '^SCALE_TX_POWER=' "$CONF" 2>/dev/null | cut -d= -f2)
        [ -z "$CUR" ] && CUR=1.0
        echo "{\"txPower\":$CUR}"
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-9]*\.?[0-9]+$'; then
          VALID=$(awk -v v="$VALUE" 'BEGIN{ if (v>=0.2 && v<=1.2) print 1; else print 0 }')
          if [ "$VALID" -eq 1 ]; then
            if grep -q '^SCALE_TX_POWER=' "$CONF" 2>/dev/null; then
              sed -i "s/^SCALE_TX_POWER=.*/SCALE_TX_POWER=$VALUE/" "$CONF"
            else
              echo "SCALE_TX_POWER=$VALUE" >> "$CONF"
            fi
            kill -SIGHUP $(pidof aalink) 2>/dev/null
            echo "{\"status\":\"ok\",\"txPower\":$VALUE}"
          else
            echo "{\"error\":\"Invalid value (0.2–1.2)\"}"
          fi
        else
          echo "{\"error\":\"Invalid float value\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  max_mcs_20)
    case "$ACTION" in
      get)
        emit_mcs_json "MAX_MCS" 7
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-7]$'; then
          set_mcs_all_cards "MAX_MCS" "$VALUE"
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"value\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (0-7)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  max_mcs_40)
    case "$ACTION" in
      get)
        emit_mcs_json "MAX_MCS_40" 4
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-7]$'; then
          set_mcs_all_cards "MAX_MCS_40" "$VALUE"
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"value\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (0-7)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;

  max_mcs_80)
    case "$ACTION" in
      get)
        emit_mcs_json "MAX_MCS_80" 2
        ;;
      set)
        if echo "$VALUE" | grep -Eq '^[0-7]$'; then
          set_mcs_all_cards "MAX_MCS_80" "$VALUE"
          kill -SIGHUP $(pidof aalink) 2>/dev/null
          echo "{\"status\":\"ok\",\"value\":$VALUE}"
        else
          echo "{\"error\":\"Invalid value (0–7)\"}"
        fi
        ;;
      *)
        echo "{\"error\":\"Unknown action\"}"
        ;;
    esac
    ;;


  *)
    echo "{\"error\":\"Unknown module\"}"
    ;;
esac
