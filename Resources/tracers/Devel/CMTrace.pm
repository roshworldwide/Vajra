# Records a Perl program through Perl's debugger hook, one JSON line per step on fd 4.
package Devel::CMTrace;
package DB;
our ($out, @vars, $n, $cap, @stack, $frames, $file, $lastdepth, %ids, $line, @ret, $ret, $deep);
BEGIN { open($out, '>&=', 4); binmode($out, ':utf8'); select((select($out), $| = 1)[0]); $n = 0; $deep = 0; $cap = $ENV{CM_CAP} || 3000; $frames = 1; @stack = ([1, 'program']); $lastdepth = 0; open(STDOUT, '>>', $ENV{CM_OUT}); $| = 1; }
sub js { my $s = shift; $s = '' unless defined $s; $s =~ s/(["\\])/\\$1/g; $s =~ s/\n/\\n/g; $s =~ s/[\x00-\x1f]/ /g; "\"$s\"" }
sub id { my $k = 0 + $_[0]; $ids{$k} ||= 1 + keys %ids }
sub text { my ($x, $d) = @_; return 'undef' unless defined $x; my $r = ref $x;
  unless ($r) { return $x if $x =~ /^-?(0|[1-9]\d{0,17})(\.\d+)?(e[+-]?\d+)?$/i; my $t = length $x > 160 ? substr($x, 0, 160) . '…' : $x; $t =~ s/(["\\])/\\$1/g; $t =~ s/\n/\\n/g; return "\"$t\"" }
  if ($r eq 'ARRAY') { return '[…]' if $d > 2; my @p = map { text($_, $d + 1) } @$x > 48 ? @$x[0 .. 47] : @$x; push @p, '…' if @$x > 48; return '[' . join(', ', @p) . ']' }
  if ($r eq 'HASH') { return '{…}' if $d > 2; my @k = sort keys %$x; $#k = 47 if @k > 48; return '{' . join(', ', map { text($_, 1) . ': ' . text($x->{$_}, $d + 1) } @k) . '}' }
  if ($r eq 'SCALAR' || $r eq 'REF') { return '#' . id($x) } return 'function' if $r eq 'CODE';
  if ("$x" =~ /=HASH\(/ || eval { %$x; 1 }) { return "#" . id($x) . " $r" if $d > 1; my @k = sort keys %$x; return '#' . id($x) . " $r {" . join(', ', map { "$_: " . text($x->{$_}, $d + 1) } @k) . '}' } return "#" . id($x) . " $r" }
sub emit { my ($e, $l, $v, $x) = @_; my $f = $stack[-1]; print $out "{\"e\":\"$e\",\"l\":$l,\"d\":$#stack,\"f\":" . js($f->[1]) . ",\"fr\":$f->[0],\"v\":[$v],\"o\":" . (-s STDOUT || 0) . ($x || '') . "}\n"; if (++$n >= $cap) { print $out "{\"e\":\"cut\"}\n"; require POSIX; POSIX::_exit(0) } }
sub scan { my ($f) = @_; open(my $h, '<', $f) or return; my %s; local $/; my $t = <$h>; $t =~ s/^\s*#.*$//mg; while ($t =~ /\b(?:my|our|local|state)\s*(\([^)]*\)|[\$\@%]\w+)/g) { my $g = $1; $s{$1} = 1 while $g =~ /([\$\@%]\w+)/g } @vars = sort keys %s; $#vars = 39 if @vars > 40 }
sub DB {
  my @c = caller(0); ($file) = $c[1] unless $file; return if $c[1] ne $file || $n >= $cap; $line = $c[2]; scan($file) unless $lastdepth++;
  my $usr = "package $c[0]; no strict; no warnings;"; my ($v, $first) = ('', 1);
  for my $k (@vars) { my ($s, $w) = (substr($k, 0, 1), substr($k, 1)); local $@;
    my $r = eval "$usr use strict 'vars'; \\$k"; next if $@ || !$r; my ($x, $t, $i) = $s eq '$' ? ($$r, ref $$r ? 'reference' : 'scalar', ref $$r ? id($$r) : 0) : ($r, $s eq '@' ? 'array' : 'hash', id($r));
    next if $s eq '$' && !defined $x; next if $s eq '@' && !@$r; next if $s eq '%' && !%$r; my $q = text($x, 0); $q = substr($q, 0, 1300); $v .= ($first ? '' : ',') . '[' . js($w) . ",\"$t\"," . js($q) . ",$i]"; $first = 0 }
  if ($deep) { $deep = 0; emit('call', $line, $v) } emit('line', $line, $v);
}
sub sub {
  my $name = ref $DB::sub ? 'function' : $DB::sub; no strict 'refs';
  if ($name !~ /^main::/ || $name =~ /BEGIN|__ANON__/ || !$file) { return &$DB::sub }
  (my $s = $name) =~ s/^main:://; push @stack, [++$frames, $s]; $deep = 1;
  if (wantarray) { @ret = &$DB::sub; my @r = @ret; emit('return', $line, '', ',"r":["list",' . js('(' . join(', ', map { text($_, 1) } @r) . ')') . ']'); pop @stack; return @r }
  elsif (defined wantarray) { $ret = &$DB::sub; my $r = $ret; emit('return', $line, '', ',"r":["scalar",' . js(text($r, 0)) . ']'); pop @stack; return $r }
  else { &$DB::sub; emit('return', $line, ''); pop @stack; return }
}
1;
