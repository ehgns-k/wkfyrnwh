#include <stdio.h>
#include <stdlib.h>
typedef struct N{struct N*prev;int data;struct N*next;}N;
N*cn(int d){N*n=malloc(sizeof(N));n->prev=n->next=NULL;n->data=d;return n;}
void insertAfter(N*curr,int data){N*newNode=cn(data);newNode->prev=curr;newNode->next=curr->next;if(curr->next!=NULL)curr->next->prev=newNode;curr->next=newNode;}
typedef struct C{int data;struct C*next;}C;
void insertLast(C**tail,int data){C*n=malloc(sizeof(C));n->data=data;if(*tail==NULL){n->next=n;*tail=n;return;}n->next=(*tail)->next;(*tail)->next=n;*tail=n;}
void deleteFirst(C**tail){C*first=(*tail)->next;if(first==*tail)*tail=NULL;else(*tail)->next=first->next;free(first);}
void cpr(C*t){C*c=t->next;do{printf("%d ",c->data);c=c->next;}while(c!=t->next);printf("\n");}
int st[100],top=-1;void push(int d){st[++top]=d;}int pop(){return st[top--];}
int evaluate(char*e){top=-1;for(int i=0;e[i];i++){char c=e[i];if(c>='0'&&c<='9')push(c-'0');else{int b=pop(),a=pop();if(c=='+')push(a+b);else if(c=='-')push(a-b);else push(a*b);}}return pop();}
int main(){
 N*head=cn(10);insertAfter(head,30);insertAfter(head,20);insertAfter(head->next->next,40);
 for(N*p=head;p;p=p->next)printf("%d ",p->data);printf("| ");N*t=head;while(t->next)t=t->next;for(;t;t=t->prev)printf("%d ",t->data);printf("| hnnp=%d\n",head->next->next->prev->data);
 C*tail=NULL;for(int i=1;i<=5;i++)insertLast(&tail,i*10);deleteFirst(&tail);tail=tail->next->next;insertLast(&tail,60);cpr(tail);
 char*ex[]={"82-3*45-+","23+4*","234*+","243*-","34*2-","324*-"};for(int i=0;i<6;i++)printf("%s=%d ",ex[i],evaluate(ex[i]));printf("\n");
 return 0;}
