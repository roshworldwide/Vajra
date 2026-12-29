# Records a Ruby program with TracePoint, one JSON line per step on fd 4.
require 'json'
module CM__
  FILE = File.expand_path(ARGV.shift); CAP = (ENV['CM_CAP'] || 3000).to_i; OUT = IO.for_fd(4, 'w'); OUT.sync = true
  @ids = {}.compare_by_identity; @stack = [[1, 'program']]; @frames = 1; @n = 0
  class << self
    def id(o) @ids[o] ||= @ids.size + 1 end
    def text(o, d = 0)
      case o
      when String then (o.length > 160 ? o[0, 160] + '…' : o).inspect
      when Symbol, Numeric, NilClass, TrueClass, FalseClass, Range then o.inspect
      when Array then d > 2 ? '[…]' : '[' + (o.first(48).map { |x| text(x, d + 1) } + (o.size > 48 ? ['…'] : [])).join(', ') + ']'
      when Hash then d > 2 ? '{…}' : '{' + o.first(48).map { |k, v| "#{text(k, d + 1)}: #{text(v, d + 1)}" }.join(', ') + '}'
      when Proc, Method then 'function'
      when Module then o.name.to_s
      else
        c = Kernel.instance_method(:class).bind(o).call; v = Kernel.instance_method(:instance_variables).bind(o).call
        d > 1 || v.empty? ? "##{id(o)} #{c}" : "##{id(o)} #{c} {" + v.first(12).map { |k| "#{k.to_s.sub('@', '')}: #{text(Kernel.instance_method(:instance_variable_get).bind(o).call(k), d + 1)}" }.join(', ') + '}'
      end
    end
    def row(n, o) [n.to_s, Kernel.instance_method(:class).bind(o).call.to_s, text(o)[0, 1300], [Array, Hash].any? { |c| c === o } ? id(o) : 0] end
    def send_(e, t, x = {})
      v = []; b = t.binding
      if b
        v = b.local_variables.first(40).map { |k| row(k, b.local_variable_get(k)) }.reject { |r| r[1] == 'NilClass' && !@set.include?(r[0]) }; v.each { |r| @set << r[0] }
        me = b.receiver; v.concat(Kernel.instance_method(:instance_variables).bind(me).call.first(12).map { |k| row(k, Kernel.instance_method(:instance_variable_get).bind(me).call(k)) }) if @stack.size > 1
      end
      STDOUT.flush; f = @stack.last
      OUT.write(JSON.generate({ e: e, l: @line, d: @stack.size - 1, f: f[1], fr: f[0], v: v, o: STDOUT.stat.size }.merge(x)) + "\n"); @n += 1
      if @n >= CAP then OUT.write("{\"e\":\"cut\"}\n"); STDOUT.flush; exit!(0) end
    end
    def go
      require 'set'; @set = Set.new; STDOUT.reopen(ENV['CM_OUT'], 'a'); STDOUT.sync = true; main = Thread.current; $0 = FILE
      TracePoint.new(:line, :call, :return, :raise) do |t|
        next unless t.path == FILE && Thread.current == main
        @line = t.lineno
        case t.event
        when :call then @frames += 1; @stack << [@frames, t.method_id.to_s]; send_('call', t)
        when :return then send_('return', t, t.return_value.nil? ? {} : { r: row('', t.return_value)[1, 2] }); @stack.pop if @stack.size > 1
        when :raise then send_('exception', t, x: "#{t.raised_exception.class}: #{t.raised_exception.message}"[0, 300])
        else send_('line', t)
        end
      end.enable
      load FILE
    end
  end
end
CM__.go
