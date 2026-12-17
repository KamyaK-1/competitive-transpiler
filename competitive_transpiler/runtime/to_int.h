// ---------------------------------------------------------------------------
// String to integer conversion
#ifndef COMPETITIVE_TRANSPILER_RUNTIME_TO_INT_H_
#define COMPETITIVE_TRANSPILER_RUNTIME_TO_INT_H_
#include "prelude.h"
#include "conversion.h"
#include "to_str.h"
#ifdef COMPETITIVE_TRANSPILER_INT_PROMOTE
#include "bigint.h"
#include "int_promote.h"
#endif

namespace pyrt {

inline int64_t ToInt(Idx x) { return x; }
inline int64_t ToInt(bool x) { return x ? 1 : 0; }
inline int64_t ToInt(const Bool8& x) { return static_cast<bool>(x) ? 1 : 0; }

inline Int ToInt(double x) { return DoubleToInt(x); }

// Reads decimal digits from s at *pos, allowing single underscores between
// digits ("1_000"), like Python's numeric literals. Appends the digits (without
// underscores) to *out. Returns false if no digit was read.

inline Int ToInt(const Str& original) {
#ifndef COMPETITIVE_TRANSPILER_INT_PROMOTE
  int64_t fast_value;
  const char* begin = original.data();
  const char* end = begin + original.size();
  const auto parsed = std::from_chars(begin, end, fast_value);
  if (parsed.ec == std::errc{} && parsed.ptr == end) return fast_value;
#endif
  const Str s = Strip(original);
  size_t i = 0;
  bool negative = false;
  if (i < s.size() && (s[i] == '+' || s[i] == '-')) {
    negative = s[i] == '-';
    ++i;
  }
  Str digits;
  const bool ok = ReadDigits(s, &i, &digits) && i == s.size();
  if (!ok) {
    Fatal("ValueError",
          "invalid literal for int() with base 10: " + Repr(original));
  }
#ifdef COMPETITIVE_TRANSPILER_INT_PROMOTE
  return Int::FromString(negative ? "-" + digits : digits);
#endif
  uint64_t value = 0;
  bool overflow = false;
  for (char c : digits) {
    const uint64_t d = static_cast<uint64_t>(c - '0');
    if (value > (UINT64_MAX - d) / 10) overflow = true;
    value = value * 10 + d;
  }
  if (value > (negative ? 9223372036854775808ULL : 9223372036854775807ULL))
    overflow = true;
#ifndef COMPETITIVE_TRANSPILER_INT_WRAP
  if (overflow) IntOverflow();
#endif
  (void)overflow;
  return static_cast<int64_t>(negative ? 0 - value : value);
}

// A fresh split result can be scanned on demand. Own the text and store
// offsets, not pointers: moving the cursor may relocate a short string.
template <typename Text, typename Item>
class SplitCursor {
 public:
  using Elem = Item;

  explicit SplitCursor(Text text) : text_(std::move(text)) {}
  SplitCursor(Text text, Text sep)
      : text_(std::move(text)), sep_(std::move(sep)) {
    if (sep_->empty()) Fatal("ValueError", "empty separator");
  }

  std::optional<Elem> operator()() {
    const size_t n = text_.size();
    if (pos_ == Text::npos) return std::nullopt;
    if (!sep_) {
      while (pos_ < n && IsSpace(text_[pos_])) ++pos_;
      if (pos_ == n) return std::nullopt;
    }
    const size_t begin = pos_;
    size_t end = n;
    if (sep_) {
      // The separator itself may contain digits. Delimit first and preserve
      // empty fields, including one after a trailing separator.
      const size_t match = text_.find(*sep_, begin);
      if (match == Text::npos) {
        pos_ = Text::npos;
      } else {
        end = match;
        pos_ = match + sep_->size();
      }
    }
    const char* start = text_.data() + begin;
    if constexpr (std::is_same_v<Elem, Int>) {
      // For whitespace splitting, parse and find the boundary in one pass.
      int64_t value;
      const char* limit = text_.data() + end;
      const auto parsed = std::from_chars(start, limit, value);
      if (!sep_) pos_ = static_cast<size_t>(parsed.ptr - text_.data());
      if (parsed.ec == std::errc{} &&
          (parsed.ptr == limit || (!sep_ && IsSpace(*parsed.ptr))))
        return Int(value);
    }
    if (!sep_) {
      while (pos_ < n && !IsSpace(text_[pos_])) ++pos_;
      end = pos_;
    }
    // Consume the field before ToInt can raise. Preserve the original type
    // for syntax, overflow handling and the error message.
    Text field(start, end - begin);
    if constexpr (std::is_same_v<Elem, Int>) {
      return ToInt(field);
    } else {
      return field;
    }
  }

 private:
  Text text_;
  std::optional<Text> sep_;
  size_t pos_ = 0;
};

template <typename Text>
SplitCursor<Text, Text> SplitView(Text text) {
  return SplitCursor<Text, Text>(std::move(text));
}

template <typename Text>
SplitCursor<Text, Text> SplitView(Text text, Text sep) {
  return SplitCursor<Text, Text>(std::move(text), std::move(sep));
}

template <typename Text>
SplitCursor<Text, Int> SplitInts(Text text) {
  return SplitCursor<Text, Int>(std::move(text));
}

template <typename Text>
SplitCursor<Text, Int> SplitInts(Text text, Text sep) {
  return SplitCursor<Text, Int>(std::move(text), std::move(sep));
}

// int(s, base): digits in the given base (2..36, or 0 to follow the prefix), an
// optional sign, and the prefix that matches the base (0x, 0o, 0b). A single
// underscore is allowed between digits and right after the prefix.
inline Int ToIntBase(const Str& original, Idx base) {
  if (base != 0 && (base < 2 || base > 36))
    Fatal("ValueError", "int() base must be >= 2 and <= 36, or 0");
  const Str s = Strip(original);
  size_t i = 0;
  bool negative = false;
  if (i < s.size() && (s[i] == '+' || s[i] == '-')) {
    negative = s[i] == '-';
    ++i;
  }
  int64_t b = base;
  bool prefixed = false;
  if (i + 1 < s.size() && s[i] == '0') {
    const char p =
        static_cast<char>(std::tolower(static_cast<unsigned char>(s[i + 1])));
    const int64_t pb = p == 'x' ? 16 : (p == 'o' ? 8 : (p == 'b' ? 2 : 0));
    if (pb != 0 && (b == 0 || b == pb)) {
      b = pb;
      i += 2;
      prefixed = true;
    }
  }
  if (b == 0) b = 10;
  const size_t digit_start = i;
  uint64_t value = 0;
  bool overflow = false;
  bool ok = true;
  bool seen_digit = false;
  bool underscore_ok =
      prefixed;  // an underscore may follow a prefix, or a digit
  bool last_underscore = false;
  for (; i < s.size() && ok; ++i) {
    const unsigned char c = static_cast<unsigned char>(s[i]);
    if (c == '_') {
      if (!underscore_ok) {
        ok = false;
        break;
      }
      underscore_ok = false;
      last_underscore = true;
      continue;
    }
    int64_t d;
    if (c >= '0' && c <= '9') {
      d = c - '0';
    } else if (std::isalpha(c)) {
      d = std::tolower(c) - 'a' + 10;
    } else {
      ok = false;
      break;
    }
    if (d >= b) {
      ok = false;
      break;
    }
    seen_digit = true;
    underscore_ok = true;
    last_underscore = false;
    const uint64_t ud = static_cast<uint64_t>(d);
    if (value > (UINT64_MAX - ud) / static_cast<uint64_t>(b)) overflow = true;
    value = value * static_cast<uint64_t>(b) + ud;
  }
  if (!seen_digit || last_underscore) ok = false;
  if (!ok) {
    Fatal("ValueError", "invalid literal for int() with base " +
                            std::to_string(base) + ": " + Repr(original));
  }
#ifdef COMPETITIVE_TRANSPILER_INT_PROMOTE
  {
    Str ds;  // digits (excluding underscores)
    for (size_t k = digit_start; k < s.size(); ++k) {
      if (s[k] != '_') ds += s[k];
    }
    return Int::FromString(negative ? "-" + ds : ds, static_cast<int>(b));
  }
#endif
  if (value > (negative ? 9223372036854775808ULL : 9223372036854775807ULL))
    overflow = true;
#ifndef COMPETITIVE_TRANSPILER_INT_WRAP
  if (overflow) IntOverflow();
#endif
  (void)overflow;
  return static_cast<int64_t>(negative ? 0 - value : value);
}

#ifdef COMPETITIVE_TRANSPILER_INT_PROMOTE
inline Int ToInt(const Int& x) { return x; }
#endif

}  // namespace pyrt

#endif  // COMPETITIVE_TRANSPILER_RUNTIME_TO_INT_H_
