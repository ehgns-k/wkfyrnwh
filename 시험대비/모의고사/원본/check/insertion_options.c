#include <stdio.h>
#include <string.h>
void run(int v){int a[5]={5,1,4,2,3};printf("v%d: ",v);for(int i=1;i<5;i++){int key=a[i];int j=i-1;
 while(1){int c; if(v==1)c=(j>=0&&a[j]>key); else if(v==2)c=(j>0&&a[j]>key); else if(v==3)c=(j>=0&&a[j]<key); else if(v==4)c=(j>=0&&a[j]>a[i]); else c=(j>=0&&a[j+1]>key); if(!c)break; a[j+1]=a[j]; j--;}
 a[j+1]=key; for(int k=0;k<5;k++)printf("%d",a[k]);printf(" ");}printf("\n");}
int main(){for(int v=1;v<=5;v++)run(v);}
