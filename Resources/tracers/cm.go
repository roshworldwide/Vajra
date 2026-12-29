package main

// Records steps on fd 4. Compiled next to a private copy of the learner's file.

import (
	cmfmt "fmt"
	cmos "os"
	cmreflect "reflect"
	cmruntime "runtime"
	cmsort "sort"
	cmstrconv "strconv"
	cmstrings "strings"
	cmsys "syscall"
)

type cmFrame struct {
	id   int
	name string
}

var cmDepth, cmFrames, cmCount, cmLast, cmCap = -1, 0, 0, 0, 3000
var cmStack []cmFrame
var cmPending string
var cmIDs = map[uintptr]int{}
var cmFile = cmos.NewFile(4, "events")
var cmReady = cmStart()

func cmStart() bool {
	if c, e := cmstrconv.Atoi(cmos.Getenv("CM_CAP")); e == nil {
		cmCap = c
	}
	if p := cmos.Getenv("CM_OUT"); p != "" {
		if f, e := cmos.OpenFile(p, cmos.O_WRONLY|cmos.O_CREATE|cmos.O_TRUNC|cmos.O_APPEND, 0600); e == nil {
			cmsys.Dup2(int(f.Fd()), 1)
		}
	}
	return true
}
func cmID(p uintptr) int {
	if p == 0 {
		return 0
	}
	if i, ok := cmIDs[p]; ok {
		return i
	}
	cmIDs[p] = len(cmIDs) + 1
	return len(cmIDs)
}
func cmText(v cmreflect.Value, d int) string {
	if !v.IsValid() {
		return "nil"
	}
	switch v.Kind() {
	case cmreflect.Bool:
		return cmstrconv.FormatBool(v.Bool())
	case cmreflect.Int, cmreflect.Int8, cmreflect.Int16, cmreflect.Int32, cmreflect.Int64:
		return cmstrconv.FormatInt(v.Int(), 10)
	case cmreflect.Uint, cmreflect.Uint8, cmreflect.Uint16, cmreflect.Uint32, cmreflect.Uint64, cmreflect.Uintptr:
		return cmstrconv.FormatUint(v.Uint(), 10)
	case cmreflect.Float32, cmreflect.Float64:
		return cmstrconv.FormatFloat(v.Float(), 'g', 10, 64)
	case cmreflect.String:
		s := []rune(v.String())
		if len(s) > 160 {
			s = append(s[:160], '…')
		}
		return cmstrconv.Quote(string(s))
	case cmreflect.Slice, cmreflect.Array:
		if d > 2 {
			return "[…]"
		}
		p := []string{}
		for i := 0; i < v.Len(); i++ {
			if i >= 48 {
				p = append(p, "…")
				break
			}
			p = append(p, cmText(v.Index(i), d+1))
		}
		return "[" + cmstrings.Join(p, ", ") + "]"
	case cmreflect.Map:
		if d > 2 {
			return "{…}"
		}
		p := []string{}
		for _, k := range v.MapKeys() {
			if len(p) >= 48 {
				break
			}
			p = append(p, cmText(k, d+1)+": "+cmText(v.MapIndex(k), d+1))
		}
		cmsort.Strings(p)
		return "{" + cmstrings.Join(p, ", ") + "}"
	case cmreflect.Struct:
		if d > 2 {
			return "{…}"
		}
		p := []string{}
		for i := 0; i < v.NumField() && i < 12; i++ {
			p = append(p, v.Type().Field(i).Name+": "+cmText(v.Field(i), d+1))
		}
		return v.Type().Name() + " {" + cmstrings.Join(p, ", ") + "}"
	case cmreflect.Ptr:
		if v.IsNil() {
			return "nil"
		}
		s := "#" + cmstrconv.Itoa(cmID(v.Pointer()))
		if d == 0 {
			s += " " + cmText(v.Elem(), 1)
		}
		return s
	case cmreflect.Interface:
		return cmText(v.Elem(), d)
	case cmreflect.Func:
		return "function"
	case cmreflect.Chan:
		return "channel, " + cmstrconv.Itoa(v.Len()) + " waiting"
	}
	return "…"
}
func cmQuote(s string) string {
	o := cmstrings.Builder{}
	o.WriteByte('"')
	for _, c := range s {
		switch {
		case c == '"' || c == '\\':
			o.WriteRune('\\')
			o.WriteRune(c)
		case c == '\n':
			o.WriteString("\\n")
		case c < 32:
			o.WriteByte(' ')
		default:
			o.WriteRune(c)
		}
	}
	return o.String() + "\""
}
func cmList(a []any) string {
	p := []string{}
	for i := 0; i+1 < len(a); i += 2 {
		v := cmreflect.ValueOf(a[i+1])
		id, k := 0, "nil"
		if v.IsValid() {
			k = cmstrings.ReplaceAll(v.Type().String(), "main.", "")
			switch v.Kind() {
			case cmreflect.Slice, cmreflect.Map, cmreflect.Ptr:
				id = cmID(v.Pointer())
			}
		}
		t := []rune(cmText(v, 0))
		if len(t) > 1300 {
			t = append(t[:1300], '…')
		}
		p = append(p, cmfmt.Sprintf("[%s,%s,%s,%d]", cmQuote(a[i].(string)), cmQuote(k), cmQuote(string(t)), id))
	}
	return cmstrings.Join(p, ",")
}
func cmSend(e string, p, l int, v, x string) {
	if len(cmStack) == 0 {
		return
	}
	cmLast = l
	o, _ := cmsys.Seek(1, 0, 2)
	t := cmStack[len(cmStack)-1]
	cmfmt.Fprintf(cmFile, "{\"e\":\"%s\",\"p\":%d,\"l\":%d,\"d\":%d,\"f\":%s,\"fr\":%d,\"v\":[%s],\"o\":%d%s}\n", e, p, l, cmDepth, cmQuote(t.name), t.id, v, o, x)
	if cmCount++; cmCount >= cmCap {
		cmfmt.Fprintln(cmFile, "{\"e\":\"cut\"}")
		cmos.Exit(0)
	}
}
// Only the main goroutine is recorded. Others run freely beside it.
var cmHome = ""

func cmHere() bool {
	b := [40]byte{}
	n := cmruntime.Stack(b[:], false)
	s := cmstrings.SplitN(string(b[:n]), " [", 2)[0]
	if cmHome == "" {
		cmHome = s
	}
	return s == cmHome
}
func cmL(p, l int, a ...any) bool {
	if cmHere() {
		cmSend("line", p, l, cmList(a), "")
	}
	return true
}
func cmEnter(n string, p, l int, a ...any) func() {
	if !cmHere() {
		return func() {}
	}
	cmDepth++
	cmFrames++
	cmStack = append(cmStack, cmFrame{cmFrames, n})
	if cmDepth > 0 {
		cmSend("call", p, l, cmList(a), "")
	}
	return func() {
		r := recover()
		if r != nil {
			cmSend("exception", 0, cmLast, "", ",\"x\":"+cmQuote(cmfmt.Sprint(r)))
		} else {
			x := ""
			if cmPending != "" {
				x = ",\"r\":" + cmPending
			}
			cmSend("return", 0, cmLast, "", x)
		}
		cmPending = ""
		cmDepth--
		cmStack = cmStack[:len(cmStack)-1]
		if r != nil {
			panic(r)
		}
	}
}
func cmR[T any](l int, x T) T {
	if !cmHere() {
		return x
	}
	cmLast = l
	v := cmreflect.ValueOf(&x).Elem()
	cmPending = "[" + cmQuote(cmstrings.ReplaceAll(v.Type().String(), "main.", "")) + "," + cmQuote(cmText(v, 0)) + "]"
	return x
}
