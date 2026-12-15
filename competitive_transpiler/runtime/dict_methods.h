// ---------------------------------------------------------------------------
// dict methods
#ifndef COMPETITIVE_TRANSPILER_RUNTIME_DICT_METHODS_H_
#define COMPETITIVE_TRANSPILER_RUNTIME_DICT_METHODS_H_
#include "prelude.h"
#include "iter_helpers.h"
#ifdef COMPETITIVE_TRANSPILER_INT_PROMOTE
#include "bigint.h"
#include "int_promote.h"
#endif

namespace pyrt {

template <typename K, typename V>
void SetItem(const Dict<K, V>& dict, const typename Identity<K>::Type& key,
             const typename Identity<V>::Type& value) {
  dict.Upsert(key, value) = value;
}

template <typename K, typename V>
V Get(const Dict<K, V>& dict, const typename Identity<K>::Type& key,
      const typename Identity<V>::Type& fallback) {
  auto* entry = dict.Find(key);
  return entry == nullptr ? fallback : entry->second;
}

template <typename K, typename V,
          typename =
              std::enable_if_t<std::is_integral_v<K> || std::is_same_v<K, Int>>>
V Get(const Dict<K, V>& dict, double key,
      const typename Identity<V>::Type& fallback) {
  K converted;
  return IntegralFloatKey(key, converted) ? Get(dict, converted, fallback)
                                          : fallback;
}

template <typename K, typename V>
V SetDefault(const Dict<K, V>& dict, const typename Identity<K>::Type& key,
             const typename Identity<V>::Type& value) {
  return dict.Upsert(key, value);
}

template <typename K, typename V,
          typename =
              std::enable_if_t<std::is_integral_v<K> || std::is_same_v<K, Int>>>
V SetDefault(const Dict<K, V>& dict, double key,
             const typename Identity<V>::Type& value) {
  K converted;
  if (!IntegralFloatKey(key, converted))
    Fatal("TypeError", "float key for an integer-keyed dict");
  return SetDefault(dict, converted, value);
}

template <typename K, typename V>
V DictPop(const Dict<K, V>& dict, const typename Identity<K>::Type& key) {
  auto* entry = dict.Find(key);
  if (entry == nullptr) RaiseKeyError(key);
  V value = entry->second;
  dict.Erase(key);
  return value;
}

template <typename K, typename V,
          typename =
              std::enable_if_t<std::is_integral_v<K> || std::is_same_v<K, Int>>>
V DictPop(const Dict<K, V>& dict, double key) {
  K converted;
  if (!IntegralFloatKey(key, converted)) RaiseKeyError(key);
  return DictPop(dict, converted);
}

template <typename K, typename V>
V DictPop(const Dict<K, V>& dict, const typename Identity<K>::Type& key,
          const typename Identity<V>::Type& fallback) {
  auto* entry = dict.Find(key);
  if (entry == nullptr) return fallback;
  V value = entry->second;
  dict.Erase(key);
  return value;
}

template <typename K, typename V,
          typename =
              std::enable_if_t<std::is_integral_v<K> || std::is_same_v<K, Int>>>
V DictPop(const Dict<K, V>& dict, double key,
          const typename Identity<V>::Type& fallback) {
  K converted;
  return IntegralFloatKey(key, converted) ? DictPop(dict, converted, fallback)
                                          : fallback;
}

// dict.pop(key, None): the value as T (an optional of the value type), or None
// when the key is missing.
template <typename T, typename K, typename V>
T PopOpt(const Dict<K, V>& dict, const typename Identity<K>::Type& key) {
  auto* entry = dict.Find(key);
  if (entry == nullptr) return T();
  T value(entry->second);
  dict.Erase(key);
  return value;
}

template <typename T, typename K, typename V,
          typename =
              std::enable_if_t<std::is_integral_v<K> || std::is_same_v<K, Int>>>
T PopOpt(const Dict<K, V>& dict, double key) {
  K converted;
  return IntegralFloatKey(key, converted) ? PopOpt<T>(dict, converted) : T();
}

template <typename K, typename V>
void Update(const Dict<K, V>& dict, const Dict<K, V>& other) {
  other.ForEach([&](const typename Dict<K, V>::Entry& e) {
    dict.Upsert(e.first, e.second) = e.second;
  });
}

template <typename K, typename V>
void DictClear(const Dict<K, V>& dict) {
  dict.Clear();
}

template <typename K, typename V>
Dict<K, V> DictCopy(const Dict<K, V>& dict) {
  Dict<K, V> result(dict.Mode());
  result.CopyFactoryFrom(dict);
  Update(result, dict);
  return result;
}

template <typename K, typename V, typename F>
Dict<K, V> WithFactory(Dict<K, V> dict, F factory) {
  dict.SetFactory(factory);
  return dict;
}

// dict(d): a plain dict, even if d is a defaultdict or a Counter.
template <typename K, typename V>
Dict<K, V> PlainCopy(const Dict<K, V>& dict) {
  Dict<K, V> result;
  Update(result, dict);
  return result;
}

}  // namespace pyrt

#endif  // COMPETITIVE_TRANSPILER_RUNTIME_DICT_METHODS_H_
