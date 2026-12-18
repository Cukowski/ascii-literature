#include <stdint.h>
void raster(uint8_t *grid,uint8_t *col,uint8_t *atlas,uint8_t *out) {
    for(int y=0;y<48;y++)for(int x=0;x<160;x++) {
        int a=grid[y*160+x];
        if(a==32)continue;
        int off=(y*160+x)*3;
        int r=col[off]-6,g=col[off+1]-11,b=col[off+2]-22;
        for(int j=0;j<22;j++){
            uint8_t *dst=out+((y*22+j+12)*1920+x*12)*3;
            uint8_t *mask=atlas+(a*22+j)*12;
            for(int i=0;i<12;i++){
                int m=*mask++;
                *dst++=6+(r*m+127)/255;
                *dst++=11+(g*m+127)/255;
                *dst++=22+(b*m+127)/255;
            }
        }
    }
}
