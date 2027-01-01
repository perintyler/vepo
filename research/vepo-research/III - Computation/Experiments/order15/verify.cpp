#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using Columns = std::array<unsigned, 5>;
using Bits = std::bitset<256>;

int count(unsigned mask) {
    int total = 0;
    while (mask) {
        mask &= mask - 1;
        ++total;
    }
    return total;
}

struct Merge {
    std::string word;
    unsigned old_rows = 0, new_rows = 0, survivors = 0;
    std::array<unsigned, 16> left{}, right{};

    explicit Merge(const std::string& order) : word(order) {
        for (unsigned i = 0; i < word.size(); ++i) {
            if (word[i] != 'n') old_rows |= 1u << i;
            if (word[i] != 'o') new_rows |= 1u << i;
        }
        survivors = old_rows & new_rows;
        for (unsigned mask = 0; mask < 16; ++mask) {
            unsigned a = 0, b = 0;
            for (unsigned i = 0; i < word.size(); ++i) {
                unsigned bit = 1u << i;
                if (old_rows & bit) {
                    if (mask & (1u << a)) left[mask] |= bit;
                    ++a;
                }
                if (new_rows & bit) {
                    if (mask & (1u << b)) right[mask] |= bit;
                    ++b;
                }
            }
        }
    }

    bool mixture(unsigned mask) const {
        int ln = 0, ld = 1, hn = 1, hd = 1;
        for (unsigned i = 0; i < word.size(); ++i) {
            unsigned prefix = (2u << i) - 1;
            int n = count(mask & prefix) - count(new_rows & prefix);
            int d = count(old_rows & prefix) - count(new_rows & prefix);
            if (!d && n > 0) return false;
            if (d > 0 && n * ld > ln * d) {
                ln = n;
                ld = d;
            }
            if (d < 0 && (-n) * hd < hn * (-d)) {
                hn = -n;
                hd = -d;
            }
        }
        return ln * hd <= hn * ld;
    }
};

void merges(std::vector<Merge>& out, std::string word, int old, int next) {
    if (!old && !next) out.emplace_back(word);
    if (old) merges(out, word + 'o', old - 1, next);
    if (next) merges(out, word + 'n', old, next - 1);
    if (old && next) merges(out, word + 's', old - 1, next - 1);
}

bool dominated(unsigned a, unsigned b, unsigned limit) {
    for (unsigned prefix = 1; prefix < limit; prefix = 2 * prefix + 1)
        if (count(a & prefix) > count(b & prefix)) return false;
    return true;
}

struct Rules {
    std::array<Bits, 256> down;
    std::vector<std::array<unsigned, 2>> complements;
    std::vector<Bits> minimum;

    void choose(const Bits& selected) {
        for (const auto& known : minimum)
            if ((known & selected) == known) return;
        for (const auto& pair : complements) {
            if (selected[pair[0]] || selected[pair[1]]) continue;
            choose(selected | down[pair[0]]);
            choose(selected | down[pair[1]]);
            return;
        }
        minimum.erase(std::remove_if(minimum.begin(), minimum.end(),
            [&](const auto& known) { return (known & selected) == selected; }),
            minimum.end());
        minimum.push_back(selected);
    }

    explicit Rules(const Merge& merge) {
        const unsigned limit = 1u << merge.word.size();
        const unsigned changed = (limit - 1) ^ merge.survivors;
        Bits forced;
        for (unsigned a = 0; a < limit; ++a) {
            if (count(a) > 4) continue;
            for (unsigned b = 0; b < limit; ++b)
                if (dominated(b, a, limit)) down[a].set(b);
            if (merge.mixture(a)) forced |= down[a];
            unsigned other = a ^ changed;
            if (count(a) == 4 && (a & merge.survivors) == merge.survivors && a < other)
                complements.push_back({a, other});
        }
        choose(forced);
    }
};

void configurations(std::set<Columns>& out, Columns columns, unsigned row) {
    if (row == 4) {
        std::sort(columns.begin(), columns.end());
        out.insert(columns);
        return;
    }
    for (unsigned a = 0; a < 5; ++a) {
        for (unsigned b = a + 1; b < 5; ++b) {
            auto next = columns;
            next[a] |= 1u << row;
            next[b] |= 1u << row;
            configurations(out, next, row + 1);
        }
    }
}

struct Transition {
    std::string order;
    Bits permission;
    std::vector<Bits> edge;
};

std::vector<Transition> build(const std::vector<Columns>& choices,
                              const std::vector<Merge>& orders,
                              std::uint64_t& trials) {
    std::vector<Transition> result;
    const auto size = choices.size();
    for (const auto& merge : orders) {
        if (merge.old_rows == merge.new_rows) continue;
        Rules rules(merge);
        if (result.size() + rules.minimum.size() > 4000)
            throw std::runtime_error("rule limit");
        const auto first = result.size();
        for (const auto& rule : rules.minimum)
            result.push_back({merge.word, rule, std::vector<Bits>(size)});
        for (unsigned a = 0; a < size; ++a) {
            Columns old;
            for (unsigned c = 0; c < 5; ++c) old[c] = merge.left[choices[a][c]];
            for (unsigned b = 0; b < size; ++b) {
                if ((trials += rules.minimum.size()) > 46000000)
                    throw std::runtime_error("configuration pair limit");
                Columns next;
                for (unsigned c = 0; c < 5; ++c) next[c] = merge.right[choices[b][c]];

                // Each distinct matching supplies one conjunction of permissions.
                std::vector<Columns> requirements;
                do {
                    Columns joined;
                    bool compatible = true;
                    for (unsigned c = 0; c < 5; ++c) {
                        joined[c] = old[c] | next[c];
                        if (((old[c] ^ next[c]) & merge.survivors) || count(joined[c]) > 4) {
                            compatible = false;
                            break;
                        }
                    }
                    if (compatible) requirements.push_back(joined);
                } while (std::next_permutation(next.begin(), next.end()));

                for (unsigned r = 0; r < rules.minimum.size(); ++r) {
                    for (const auto& need : requirements) {
                        if (std::all_of(need.begin(), need.end(),
                            [&](unsigned mask) { return rules.minimum[r][mask]; })) {
                            result[first + r].edge[a].set(b);
                            break;
                        }
                    }
                }
            }
        }
    }
    return result;
}

struct State {
    Bits family;
    unsigned parent;
    unsigned rule;
};

void explore(const std::vector<Transition>& rules, unsigned size) {
    Bits all;
    for (unsigned c = 0; c < size; ++c) all.set(c);
    std::vector<State> history{{all, 0, 0}};
    std::vector<unsigned> minimal{0};
    unsigned trials = 0;
    for (unsigned id = 0; id < history.size(); ++id) {
        if (std::find(minimal.begin(), minimal.end(), id) == minimal.end()) continue;
        const auto current = history[id].family;
        for (unsigned r = 0; r < rules.size(); ++r) {
            if (++trials > 1500000) throw std::runtime_error("family transition limit");
            Bits next;
            for (unsigned c = 0; c < size; ++c)
                if (current[c]) next |= rules[r].edge[c];
            if (next.none()) {
                std::vector<unsigned> trace{r};
                for (unsigned from = id; from; from = history[from].parent)
                    trace.push_back(history[from].rule);
                std::cout << "obstruction " << trace.size()
                          << " steps, family transitions " << trials << '\n';
                for (auto it = trace.rbegin(); it != trace.rend(); ++it) {
                    const auto& rule = rules[*it];
                    std::cout << rule.order;
                    for (unsigned i = 0; i < rule.permission.size(); ++i)
                        if (rule.permission[i]) std::cout << ' ' << i;
                    std::cout << '\n';
                }
                return;
            }
            if (std::any_of(minimal.begin(), minimal.end(),
                [&](unsigned old) { return (history[old].family & next) == history[old].family; }))
                continue;
            minimal.erase(std::remove_if(minimal.begin(), minimal.end(),
                [&](unsigned old) { return (history[old].family & next) == next; }),
                minimal.end());
            minimal.push_back(static_cast<unsigned>(history.size()));
            history.push_back({next, id, r});
            if (minimal.size() > 5000) throw std::runtime_error("antichain limit");
        }
    }
    std::cout << "universal closure, family transitions " << trials
              << ", minimal families " << minimal.size() << '\n';
}

int main() {
    try {
        std::set<Columns> unique;
        configurations(unique, {}, 0);
        const std::vector<Columns> choices(unique.begin(), unique.end());
        if (choices.size() > Bits{}.size()) throw std::runtime_error("configuration limit");
        std::vector<Merge> orders;
        merges(orders, "", 4, 4);
        std::uint64_t pairs = 0;
        const auto rules = build(choices, orders, pairs);
        std::cout << "configurations " << choices.size() << ", rules " << rules.size()
                  << ", configuration pair trials " << pairs << '\n';
        explore(rules, static_cast<unsigned>(choices.size()));
    } catch (const std::exception& e) {
        std::cerr << "inconclusive: " << e.what() << '\n';
        return 1;
    }
}
