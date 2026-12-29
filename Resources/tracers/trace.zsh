# Records a Zsh script with the DEBUG trap. Steps share the output stream, so order is exact.
typeset -g __cm_file=$1 __cm_n=0 __cm_cap=${CM_CAP:-3000} __cm_names; shift
__cm_names=$(/usr/bin/perl -e 'local $/; open F, "<", shift; $_ = <F>; s/^\s*#.*$//mg; my (%s, @o); while (/(?:^|[\s;(&|])(?:(?:for|local|declare|typeset|integer|float|export|readonly)\s+(?:-\w+\s+)*)?([A-Za-z_]\w*)(?=(?:\[[^\]]*\])?\+?=|\s+in\s)/g) { push @o, $1 unless $s{$1}++ } while (/\(\(\s*([A-Za-z_]\w*)\s*(?:[-+*\/%]?=|\+\+|--)/g) { push @o, $1 unless $s{$1}++ } while (/\bread\s+(?:-\w+\s+)*([A-Za-z_][\w ]*)/g) { for (split " ", $1) { push @o, $_ unless $s{$_}++ } } $#o = 29 if @o > 30; print "@o"' $__cm_file)
__cm_step() {
  emulate -L zsh; (( ZSH_SUBSHELL )) && return 0; [[ $1 == $__cm_file ]] || return 0; local __l=$2 __x __o="" __d=$(( ${#funcstack} - 2 )); (( __d < 0 )) && __d=0; (( __d )) && __l=$(( __l + ${funcsourcetrace[2]##*:} ))
  for __x in ${=__cm_names}; do (( ${(P)+__x} )) || continue
    if [[ ${(Pt)__x} == *(array|association)* ]]; then if [[ ${(Pt)__x} == *association* ]]; then __o+=$'\x1f'$__x$'\x1e'h$'\x1e'$'\x1d'${(Pkvpj:\x1d:)__x}; else __o+=$'\x1f'$__x$'\x1e'a$'\x1e'$'\x1d'${(Ppj:\x1d:)__x}; fi
    else __o+=$'\x1f'$__x$'\x1e's$'\x1e'${(P)__x}; fi; done
  (( __cm_n++ )); print -rn -- $'\x02'$__l$'\x1c'$__d$'\x1c'${funcstack[2]}$'\x1c'$__o$'\x03'
  if (( __cm_n >= __cm_cap )); then print -rn -- $'\x02cut\x03'; kill -9 $$; fi; return 0
}
setopt DEBUG_BEFORE_CMD
trap '__cm_step "${(%):-%x}" "${(%):-%I}"' DEBUG
. $__cm_file
__cm_code=$?; trap - DEBUG; exit $__cm_code
