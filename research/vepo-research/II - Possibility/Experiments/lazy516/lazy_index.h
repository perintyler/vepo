#define ARRAY_LEN(a) (sizeof(a)/sizeof((a)[0]))
typedef struct {
    uint64_t valid;
    unsigned char flags[(FILE_COUNT+7)/8];
    unsigned char choice[CACHE_COUNT];
} State;

#ifdef VEPO_LAZY_INDEX_TEST
uint64_t counts[5];
#define CHARGE(i,n) counts[i] += (n)
#else
#define CHARGE(i,n) ((void)0)
#endif

size_t size_state(void) { return sizeof(State); }
void init(State *s) { memset(s, 0, sizeof(State)); }
int toggle(State *s, unsigned b) {
    if (b >= FILE_COUNT) return -1;
    s->flags[b >> 3] ^= (unsigned char)(1u << (b & 7));
    s->valid &= ~((uint64_t)dirty_lo[b] | ((uint64_t)dirty_hi[b] << 32));
    return 0;
}
static unsigned bit_at(const State *s, unsigned b) {
    return (s->flags[b >> 3] >> (b & 7)) & 1u;
}
static unsigned best(State *s, unsigned n) {
    unsigned base = roots[n], width = roots[n+1]-base;
    if (width == 1) return base;
    unsigned k = cache_id[n];
    uint64_t bit = UINT64_C(1) << k;
    if (!(s->valid & bit)) {
        CHARGE(0,1);
        CHARGE(1,input_off[k+1]-input_off[k]);
        CHARGE(2,term_off[k+1]-term_off[k]);
        CHARGE(4,width-1);
        uint32_t old = 0;
        for (unsigned i=input_off[k]; i<input_off[k+1]; i++)
            old |= (uint32_t)(1u-bit_at(s, input_bit[i])) << (i-input_off[k]);
        int32_t value[128] = {0};
        for (unsigned i=term_off[k]; i<term_off[k+1]; i++) {
            if (mask[i] & ~old) continue;
            CHARGE(3,end_at[i+1]-end_at[i]);
            for (unsigned j=end_at[i]; j<end_at[i+1]; j++) {
                int32_t v = (int32_t)(coeff[j] >> 1);
                value[dest[j]] += (coeff[j] & 1) ? -v : v;
            }
        }
        unsigned winner = 0;
        for (unsigned j=1; j<width; j++)
            if (value[j] < value[winner]) winner=j;
        s->choice[k]=(unsigned char)winner;
        s->valid |= bit;
    }
    return base+s->choice[k];
}

#include "file_guard.h.in"
int selected(State *s, unsigned n) {
    return live(s, n) ? (int)rootpos[best(s, n)] : -1;
}

#include "file_lookup.h.in"
