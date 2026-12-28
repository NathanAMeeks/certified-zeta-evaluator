/* t111_hybrid A (Nathan A. Meeks & Grok; candidate): ahtrim IN OUT NKEEP -- copy of the v9 AH cache (AHC1) keeping entries n=1..NKEEP
   bit-for-bit and the SAME ARAD (max error radius over ALL stored entries of IN, so every bound fftzi derives is identical to using IN).
   The full FNV-1a checksum of IN is verified first (same function as fftzi ah_load); OUT gets the FNV-1a of its own bytes (ah_load checks it
   on every load). Written to OUT.tmp.<pid>, fsync, rename. rc 0 ok; 2 IN unreadable/bad checksum; 3 NKEEP > stored; 4 write error. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static unsigned long long fnv(const void*p,size_t n,unsigned long long h){const unsigned char*c=p;for(size_t i=0;i<n;i++){h^=c[i];h*=1099511628211ULL;}return h;}
int main(int argc,char**argv){
  if(argc!=4){fprintf(stderr,"usage: ahtrim IN OUT NKEEP\n");return 1;}
  long long keep=atoll(argv[3]); FILE*f=fopen(argv[1],"rb"); if(!f) return 2; char mg[4]; long long nc=0; double ar=0; unsigned long long ck=0,h=1469598103934665603ULL;
  if(fread(mg,1,4,f)!=4||memcmp(mg,"AHC1",4)||fread(&nc,8,1,f)!=1||fread(&ar,8,1,f)!=1||nc<=0){fclose(f);return 2;}
  double*AH=malloc(nc*8),*AL=malloc(nc*8); if(!AH||!AL||fread(AH,8,nc,f)!=(size_t)nc||fread(AL,8,nc,f)!=(size_t)nc||fread(&ck,8,1,f)!=1){fclose(f);return 2;} fclose(f);
  h=fnv(&nc,8,h); h=fnv(&ar,8,h); h=fnv(AH,nc*8,h); h=fnv(AL,nc*8,h); if(h!=ck){fprintf(stderr,"ahtrim: IN checksum mismatch\n");return 2;}
  if(keep<1||keep>nc){fprintf(stderr,"ahtrim: NKEEP %lld > stored %lld\n",keep,nc);return 3;}
  char tmp[4096]; snprintf(tmp,sizeof tmp,"%s.tmp.%d",argv[2],(int)getpid()); FILE*o=fopen(tmp,"wb"); if(!o) return 4;
  unsigned long long h2=1469598103934665603ULL; h2=fnv(&keep,8,h2); h2=fnv(&ar,8,h2); h2=fnv(AH,keep*8,h2); h2=fnv(AL,keep*8,h2);
  int ok=fwrite("AHC1",1,4,o)==4&&fwrite(&keep,8,1,o)==1&&fwrite(&ar,8,1,o)==1&&fwrite(AH,8,keep,o)==(size_t)keep&&fwrite(AL,8,keep,o)==(size_t)keep&&fwrite(&h2,8,1,o)==1;
  ok=ok&&fflush(o)==0&&fsync(fileno(o))==0; ok=(fclose(o)==0)&&ok; if(!ok||rename(tmp,argv[2])){unlink(tmp);return 4;}
  printf("ahtrim ok kept=%lld of %lld arad=%.17g\n",keep,nc,ar); return 0; }
