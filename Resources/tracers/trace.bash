# Records a Bash script with the DEBUG trap. Works with the Bash 3.2 that macOS ships. Steps share the output stream, so order is exact.
__cm_file=$1; shift; __cm_n=0; __cm_cap=${CM_CAP:-3000}; __cm_prev=1
__cm_names=$(/usr/bin/perl -e 'local $/; open F, "<", shift; $_ = <F>; s/^\s*#.*$//mg; my (%s, @o); while (/(?:^|[\s;(&|])(?:(?:for|local|declare|typeset|export|readonly)\s+(?:-\w+\s+)*)?([A-Za-z_]\w*)(?=(?:\[[^\]]*\])?\+?=|\s+in\s)/g) { push @o, $1 unless $s{$1}++ } while (/\(\(\s*([A-Za-z_]\w*)\s*(?:[-+*\/%]?=|\+\+|--)/g) { push @o, $1 unless $s{$1}++ } while (/;\s*([A-Za-z_]\w*)(?:\+\+|--)/g) { push @o, $1 unless $s{$1}++ } while (/\bread\s+(?:-\w+\s+)*([A-Za-z_][\w ]*)/g) { for (split " ", $1) { push @o, $_ unless $s{$_}++ } } $#o = 29 if @o > 30; print "@o"' "$__cm_file")
__cm_trap() {
  local __l=$1; [ "$BASH_SUBSHELL" -gt 0 ] && return 0; local __d=$((${#FUNCNAME[@]} - 2)); [ "$__d" -lt 0 ] && __d=0
  [ "${BASH_SOURCE[1]}" = "$__cm_file" ] || return 0
  local __x __o="" __k; for __x in $__cm_names; do
    eval "__k=\${#$__x[@]}"; [ "$__k" = 0 ] && continue
    if [ "$__k" -gt 1 ] || case "$(declare -p "$__x" 2>/dev/null)" in declare\ -a*) true;; *) false;; esac; then local __t="" __v; eval "for __v in \"\${$__x[@]}\"; do __t=\"\$__t\"\$'\\x1d'\"\$__v\"; done"; __o="$__o"$'\x1f'"$__x"$'\x1e'"a"$'\x1e'"$__t"
    else eval "__v=\$$__x"; __o="$__o"$'\x1f'"$__x"$'\x1e'"s"$'\x1e'"$__v"; fi; done
  __cm_n=$((__cm_n + 1)); printf '\x02%s\x1c%s\x1c%s\x1c%s\x03' "$__l" "$__d" "${FUNCNAME[1]}" "$__o"
  if [ "$__cm_n" -ge "$__cm_cap" ]; then printf '\x02cut\x03'; kill -9 $$; fi; return 0
}
set -o functrace
trap '__cm_trap $LINENO' DEBUG
. "$__cm_file"
__cm_code=$?; trap - DEBUG; exit $__cm_code
