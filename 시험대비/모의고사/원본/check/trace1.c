#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct N { struct N* prev; int data; struct N* next; } N;
N* cn(int d){N*n=malloc(sizeof(N));n->prev=n->next=NULL;n->data=d;return n;}
void pr(N*h){for(;h;h=h->next)printf("%d ",h->data);printf("\n");}
void prr(N*h){while(h->next)h=h->next;for(;h;h=h->prev)printf("%d ",h->data);printf("\n");}
void dinsFront(N**h,int d){N*n=cn(d);if(!*h){*h=n;return;}n->next=*h;(*h)->prev=n;*h=n;}
/* R1-2 faulty insertAfter */
void bad(N* head,int target,int data){N*curr=head;while(curr!=NULL&&curr->data!=target)curr=curr->next;if(curr==NULL)return;
 N*newNode=cn(data);newNode->prev=curr;newNode->next=curr->next;curr->next=newNode;if(newNode->next!=NULL)curr->next->prev=newNode;}
/* circular */
typedef struct C{int data;struct C*next;}C;
void cFront(C**tail,int data){C*n=malloc(sizeof(C));n->data=data;if(*tail==NULL){*tail=n;n->next=n;return;}n->next=(*tail)->next;(*tail)->next=n;}
void cLast(C**tail,int data){cFront(tail,data);*tail=(*tail)->next;}
void cpr(C*tail){C*c=tail->next;do{printf("%d ",c->data);c=c->next;}while(c!=tail->next);printf("\n");}
void jos(C*head){C*curr=head;while(curr->next!=curr){C*del=curr->next;printf("%d ",del->data);curr->next=del->next;free(del);curr=curr->next;}printf("%d\n",curr->data);}
/* stack generic */
#define SMAX 100
int MAXS=100; int stack[SMAX]; int top=-1; int full=0,empty=0;
void push(int d){if(top==MAXS-1){printf("[가득]");full++;return;}top++;stack[top]=d;}
int pop(){if(top==-1){printf("[비어]");empty++;return -1;}int d=stack[top];top--;return d;}
int peek(){if(top==-1){printf("[비어]");empty++;return -1;}return stack[top];}
void sprint(){for(int i=top;i>=0;i--)printf("[%d] %d\n",i,stack[i]);}
int check(char*s){top=-1;for(int i=0;s[i]!='\0';i++){if(s[i]=='('||s[i]=='[')push(s[i]);else if(s[i]==')'){if(top==-1||pop()!='(')return 0;}else if(s[i]==']'){if(top==-1||pop()!='[')return 0;}}return top==-1;}
/* circular queue */
#define QM 5
int queue[QM]; int front=0,rear=0,qfull=0;
int isEmpty(){return front==rear;} int isFull(){return (rear+1)%QM==front;}
void enqueue(int d){if(isFull()){printf("[큐가득]");qfull++;return;}rear=(rear+1)%QM;queue[rear]=d;}
int dequeue(){if(isEmpty())return -1;front=(front+1)%QM;return queue[front];}
int size(){return (rear-front+QM)%QM;}
void qprint(){int i=front;while(i!=rear){i=(i+1)%QM;printf("%d ",queue[i]);}printf("\n");}
/* trees */
typedef struct T{int data;struct T*left,*right;int height;}T;
T* tn(int d){T*n=malloc(sizeof(T));n->data=d;n->left=n->right=NULL;n->height=1;return n;}
T* bins(T*r,int d){if(!r)return tn(d);if(d<r->data)r->left=bins(r->left,d);else if(d>r->data)r->right=bins(r->right,d);return r;}
T* fmin(T*r){while(r->left)r=r->left;return r;}
int freed=-1;
T* bdel(T*root,int data){if(root==NULL)return NULL;if(data<root->data)root->left=bdel(root->left,data);else if(data>root->data)root->right=bdel(root->right,data);
 else{ if(!root->left&&!root->right){freed=root->data;free(root);return NULL;} else if(!root->left){T*t=root->right;freed=root->data;free(root);return t;} else if(!root->right){T*t=root->left;freed=root->data;free(root);return t;}
 else{T*t=fmin(root->right);root->data=t->data;root->right=bdel(root->right,t->data);}} return root;}
void pre(T*r){if(!r)return;printf("%d ",r->data);pre(r->left);pre(r->right);}
void lvl(T*r){T*q[64];int f=0,b=0;q[b++]=r;while(f<b){T*x=q[f++];printf("%d ",x->data);if(x->left)q[b++]=x->left;if(x->right)q[b++]=x->right;}printf("\n");}
void path(T*r,int k){while(r){printf("%d ",r->data);if(k==r->data)break;r=k<r->data?r->left:r->right;}printf("\n");}
int gh(T*n){return n?n->height:0;} int mx(int a,int b){return a>b?a:b;} void uh(T*n){n->height=1+mx(gh(n->left),gh(n->right));}
int gb(T*n){return n?gh(n->left)-gh(n->right):0;}
T* rR(T*n){T*c=n->left;n->left=c->right;c->right=n;uh(n);uh(c);printf("(R@%d)",n->data);return c;}
T* lR(T*n){T*c=n->right;n->right=c->left;c->left=n;uh(n);uh(c);printf("(L@%d)",n->data);return c;}
T* ains(T*r,int d){if(!r)return tn(d);if(d<r->data)r->left=ains(r->left,d);else if(d>r->data)r->right=ains(r->right,d);else return r;uh(r);int bf=gb(r);
 if(bf>1&&d<r->left->data)return rR(r); if(bf<-1&&d>r->right->data)return lR(r);
 if(bf>1&&d>r->left->data){r->left=lR(r->left);return rR(r);} if(bf<-1&&d<r->right->data){r->right=rR(r->right);return lR(r);} return r;}
void bfpre(T*r){if(!r)return;printf("%d(%d) ",r->data,gb(r));bfpre(r->left);bfpre(r->right);}
int func7(T*root){if(root==NULL)return 0;int r=func7(root->right);printf("%d ",root->data);int l=func7(root->left);if(l==0&&r==0)return 1;return l+r;}
/* graph */
typedef struct G{int vertex;struct G*next;}G;
G* adj[8]; int visited[8];
void addEdge(int u,int v){G*n=malloc(sizeof(G));n->vertex=v;n->next=NULL;if(!adj[u])adj[u]=n;else{G*t=adj[u];while(t->next)t=t->next;t->next=n;}}
void und(int u,int v){addEdge(u,v);addEdge(v,u);}
void DFS(int v){visited[v]=1;printf("%d ",v);for(G*t=adj[v];t;t=t->next)if(!visited[t->vertex])DFS(t->vertex);}
int BF,BR;
void BFS(int start){int q[8];int f=0,r=0;visited[start]=1;q[r++]=start;while(f<r){int v=q[f++];printf("%d ",v);for(G*t=adj[v];t;t=t->next){int nx=t->vertex;if(visited[nx]==0){visited[nx]=1;q[r++]=nx;}}}printf("\n");BF=f;BR=r;}
void reset(){memset(adj,0,sizeof adj);memset(visited,0,sizeof visited);}
void lst(int n,int a[][4]){reset();for(int i=0;i<n;i++)for(int k=0;a[i][k]>=0;k++)addEdge(i,a[i][k]);}
int M[5][5]={{0,1,1,0,0},{0,0,0,1,0},{0,1,0,0,1},{0,0,0,0,1},{1,0,0,0,0}}; int mv[5];
void mdfs(int v){mv[v]=1;printf("%d ",v);for(int j=0;j<5;j++)if(M[v][j]&&!mv[j])mdfs(j);}
/* sorts */
void pa(int*a,int n){for(int i=0;i<n;i++)printf("%d ",a[i]);printf("\n");}
void sel(int*a,int n,int show){for(int i=0;i<n-1;i++){int m=i;for(int j=i+1;j<n;j++)if(a[j]<a[m])m=j;if(m==i&&show)printf("(self)");int t=a[i];a[i]=a[m];a[m]=t;if(show){printf("%d회전: ",i+1);pa(a,n);}}}
void bub(int*a,int n,int show){for(int i=0;i<n-1;i++){for(int j=0;j<n-1-i;j++)if(a[j]>a[j+1]){int t=a[j];a[j]=a[j+1];a[j+1]=t;}if(show){printf("%d회전: ",i+1);pa(a,n);}}}
int cmp; int lines;
void bub2(int*a,int n){lines=0;cmp=0;for(int i=0;i<n-1;i++){int sw=0;for(int j=0;j<n-1-i;j++){cmp++;if(a[j]>a[j+1]){int t=a[j];a[j]=a[j+1];a[j+1]=t;sw=1;}}lines++;printf("%d회전: ",i+1);pa(a,n);if(sw==0)break;}}
int shifts;
void ins(int*a,int n,int show){shifts=0;cmp=0;for(int i=1;i<n;i++){int key=a[i];int j=i-1;while(j>=0&&(cmp++,a[j]>key)){a[j+1]=a[j];j--;shifts++;}a[j+1]=key;if(show){printf("%d회전: ",i);pa(a,n);}}}
void swp(int*a,int*b){int t=*a;*a=*b;*b=t;}
int pcalls; int W[16]; int wn;
int part(int*arr,int low,int high){pcalls++;int pivot=arr[high];int i=low-1;for(int j=low;j<high;j++)if(arr[j]<pivot){i++;swp(&arr[i],&arr[j]);}swp(&arr[i+1],&arr[high]);printf("  part(%d,%d)->%d : ",low,high,i+1);pa(W,wn);return i+1;}
void qs(int*a,int l,int h){if(l<h){int p=part(a,l,h);qs(a,l,p-1);qs(a,p+1,h);}}
int part2(int*arr,int low,int high){pcalls++;int mid=(low+high)/2;swp(&arr[mid],&arr[high]);int pivot=arr[high];int i=low-1;for(int j=low;j<high;j++)if(arr[j]<pivot){i++;swp(&arr[i],&arr[j]);}swp(&arr[i+1],&arr[high]);printf("  part2(%d,%d)->%d : ",low,high,i+1);pa(W,wn);return i+1;}
void qs2(int*a,int l,int h){if(l<h){int p=part2(a,l,h);qs2(a,l,p-1);qs2(a,p+1,h);}}
int tmp[16]; int mcall;
void merge(int*arr,int low,int mid,int high){int i=low,j=mid+1,k=low;while(i<=mid&&j<=high){if(arr[i]<=arr[j])tmp[k++]=arr[i++];else tmp[k++]=arr[j++];}while(i<=mid)tmp[k++]=arr[i++];while(j<=high)tmp[k++]=arr[j++];for(int t=low;t<=high;t++)arr[t]=tmp[t];mcall++;printf("  merge#%d(%d,%d,%d): ",mcall,low,mid,high);pa(W,wn);}
void ms(int*a,int l,int h){if(l<h){int m=l+(h-l)/2;ms(a,l,m);ms(a,m+1,h);merge(a,l,m,h);}}
/* hashing */
void hlin(int*k,int n){int t[10];memset(t,-1,sizeof t);for(int x=0;x<n;x++){int h=k[x]%10;while(t[h]!=-1)h=(h+1)%10;t[h]=k[x];printf("%d->%d ",k[x],h);}printf("\n");}
void hquad(int*k,int n){int t[10];memset(t,-1,sizeof t);for(int x=0;x<n;x++){int h0=k[x]%10,i=0,h=h0;while(t[h]!=-1){i++;h=(h0+i*i)%10;}t[h]=k[x];printf("%d->%d ",k[x],h);}printf("\n");}
void hdbl(int*k,int n){int t[10];memset(t,-1,sizeof t);for(int x=0;x<n;x++){int h1=k[x]%10,h2=7-k[x]%7,i=0,h=h1;while(t[h]!=-1){i++;h=(h1+i*h2)%10;}t[h]=k[x];printf("%d->%d ",k[x],h);}printf("\n");}
void bsearch_trace(int*a,int n,int key){int low=0,high=n-1,c=0;while(low<=high){int mid=(low+high)/2;c++;printf("%d ",a[mid]);if(a[mid]==key)break;else if(a[mid]<key)low=mid+1;else high=mid-1;}printf(" (%d)\n",c);}
int main(){
 printf("== R1-2 doubly\n"); {N*h=NULL;dinsFront(&h,30);dinsFront(&h,20);dinsFront(&h,10);bad(h,10,15);bad(h,30,35);pr(h);prr(h);printf("head->next->prev->data=%d\n",h->next->prev->data);}
 printf("== R1-3 circular\n"); {C*t=NULL;cLast(&t,10);cFront(&t,20);cLast(&t,30);cFront(&t,40);cLast(&t,50);cpr(t);printf("tail=%d\n",t->data);}
 printf("== R1-5 postfix\n"); {top=-1;MAXS=100;char e[]="82-3*45-+";int mxs=0;for(int i=0;e[i];i++){if(e[i]>='0'&&e[i]<='9')push(e[i]-'0');else{int b=pop(),a=pop();if(e[i]=='+')push(a+b);else if(e[i]=='-')push(a-b);else push(a*b);}if(top+1>mxs)mxs=top+1;}printf("%d max%d\n",pop(),mxs);}
 printf("== R1-6 cq\n"); {front=rear=0;for(int i=1;i<=5;i++)enqueue(i*10);dequeue();dequeue();enqueue(50);enqueue(60);printf("q:");for(int i=0;i<5;i++)printf("%d ",queue[i]);printf("f%d r%d\n",front,rear);
   enqueue(70);printf("\n");dequeue();dequeue();dequeue();enqueue(70);enqueue(80);printf("f%d r%d\n",front,rear);}
 printf("== R1-8 AVL\n"); {T*r=NULL;int s[]={50,20,70,10,30};for(int i=0;i<5;i++)r=ains(r,s[i]);bfpre(r);printf("\n");r=ains(r,25);printf("\n");bfpre(r);printf("\n");lvl(r);}
 printf("== R1-9 matrix DFS\n"); {mdfs(0);printf("\n");}
 printf("== R1-10 ins sorted cmp\n"); {int a[]={1,2,3,4,5,6};ins(a,6,0);printf("cmp=%d\n",cmp);}
 printf("== R1-11 2-pass\n"); {int a[]={5,2,4,6,1,3},b[]={5,2,4,6,1,3},c[]={5,2,4,6,1,3};sel(a,6,1);bub(b,6,1);ins(c,6,1);}
 printf("== R1-12 merge\n"); {int a[]={38,27,43,3,9,82,10};memcpy(W,a,sizeof a);wn=7;mcall=0;ms(W,0,6);}
 printf("== R1-13 quick\n"); {int a[]={4,7,1,6,3,5};memcpy(W,a,sizeof a);wn=6;pcalls=0;qs(W,0,5);printf("calls %d\n",pcalls);int b[]={1,2,3,4,5,6};memcpy(W,b,sizeof b);pcalls=0;qs(W,0,5);printf("sorted calls %d\n",pcalls);}
 printf("== R1-14 bubble2\n"); {int a[]={6,1,2,3,4,5};bub2(a,6);printf("lines%d cmp%d\n",lines,cmp);int b[]={2,3,4,5,6,1};bub2(b,6);printf("lines%d cmp%d\n",lines,cmp);}
 printf("== R1-15 hash\n"); {int k[]={25,35,15,46};hlin(k,4);int a[15];for(int i=0;i<15;i++)a[i]=i*2;int w=0;for(int key=-1;key<31;key++){int low=0,high=14,c=0;while(low<=high){int mid=(low+high)/2;c++;if(a[mid]==key)break;else if(a[mid]<key)low=mid+1;else high=mid-1;}if(c>w)w=c;}printf("max probes15=%d\n",w);}
 printf("== R1-s1 singly via doubly\n"); /* do with simple list */
 { typedef struct S{int data;struct S*next;}S; S*head=NULL; int ops[]={30,10,30,20}; for(int i=0;i<4;i++){S*n=malloc(sizeof(S));n->data=ops[i];n->next=head;head=n;}
   int dels[]={30,20,40}; for(int d=0;d<3;d++){S*prev=NULL,*curr=head;while(curr){if(curr->data==dels[d]){if(prev==NULL){printf("(head-del %d)",dels[d]);head=curr->next;}else prev->next=curr->next;free(curr);break;}prev=curr;curr=curr->next;}}
   {S*n=malloc(sizeof(S));n->data=40;n->next=head;head=n;}
   {S*prev=NULL,*curr=head;while(curr){if(curr->data==30){if(prev==NULL){printf("(head-del30)");head=curr->next;}else prev->next=curr->next;free(curr);break;}prev=curr;curr=curr->next;}}
   for(S*c=head;c;c=c->next)printf("%d ",c->data);printf("\n"); }
 printf("== R1-s2 stack MAX4\n"); {MAXS=4;top=-1;full=empty=0;push(5);push(3);printf("%d ",pop());push(7);push(9);push(1);push(4);printf("%d ",peek());int a=pop();int b=pop();push(a-b);printf("%d ",pop());printf("%d ",pop());printf("%d ",pop());printf("%d ",pop());printf("\nfull%d empty%d top%d stack1=%d\n",full,empty,top,stack[1]);}
 printf("== R1-s3 cq\n"); {front=rear=0;qfull=0;memset(queue,0,sizeof queue);for(int i=1;i<=6;i++)enqueue(i*10);dequeue();dequeue();enqueue(70);enqueue(80);printf("%d ",dequeue());enqueue(90);printf("\nfull%d f%d r%d rest:",qfull,front,rear);while(!isEmpty())printf("%d ",dequeue());printf("\n");}
 printf("== R1-s4 BST\n"); {T*r=NULL;int s[]={50,30,70,20,40,60,80,35,45,65};for(int i=0;i<10;i++)r=bins(r,s[i]);r=bdel(r,30);printf("freed%d ",freed);pre(r);printf("\n");r=bdel(r,50);printf("freed%d ",freed);pre(r);printf("\n");}
 printf("== R1-s5 graph\n"); {int a[6][4]={{2,1,-1},{0,3,4,-1},{0,4,-1},{1,5,-1},{1,2,5,-1},{3,4,-1}};lst(6,a);BFS(0);memset(visited,0,sizeof visited);DFS(0);printf("\n");}
 printf("\n######## ROUND 2\n");
 printf("== R2-2 doubly ptr\n"); {N*h=NULL;for(int i=5;i>=1;i--)dinsFront(&h,i*10);N*p=h->next->next;p->prev->next=p->next;p->next->prev=p->prev;printf("%d %d %d\n",h->next->next->data,p->next->prev->data,p->prev->next->data);}
 printf("== R2-3 josephus\n"); {C*t=NULL;for(int i=1;i<=6;i++)cLast(&t,i);jos(t->next);}
 printf("== R2-4 stack seq\n"); {MAXS=100;top=-1;memset(stack,0,sizeof stack);push(1);push(2);pop();push(3);push(4);pop();pop();printf("top%d s0=%d s1=%d s2=%d\n",top,stack[0],stack[1],stack[2]);}
 printf("== R2-5 brackets\n"); {MAXS=100;printf("%d %d %d\n",check("([()])"),check("([)]"),check("(()"));}
 printf("== R2-7 tree func\n"); {T*r=tn(1);r->left=tn(2);r->right=tn(3);r->left->left=tn(4);r->left->right=tn(5);r->left->right->left=tn(7);r->right->right=tn(6);int x=func7(r);printf(" ret %d\n",x);}
 printf("== R2-8 AVL\n"); {T*r=NULL;int s[]={40,20,60,10,30,50,70};for(int i=0;i<7;i++)r=ains(r,s[i]);r=ains(r,25);bfpre(r);printf("\n");r=ains(r,27);printf("\n");bfpre(r);printf("\n");lvl(r);}
 printf("== R2-9 graph\n"); {reset();und(0,3);und(0,1);und(1,2);und(3,2);und(1,4);for(int i=0;i<5;i++){printf("adj%d:",i);for(G*t=adj[i];t;t=t->next)printf("%d ",t->vertex);printf("\n");}DFS(0);printf("\n");}
 printf("== R2-10 selection cmp sorted n\n");
 printf("== R2-11 insertion\n"); {int a[]={5,1,4,2,3};ins(a,5,1);printf("shifts%d\n",shifts);}
 printf("== R2-12 merge 8\n"); {int a[]={6,3,8,1,5,2,7,4};memcpy(W,a,sizeof a);wn=8;mcall=0;ms(W,0,7);}
 printf("== R2-13 quick mid\n"); {int a[]={1,2,3,4,5,6,7};memcpy(W,a,sizeof a);wn=7;pcalls=0;qs2(W,0,6);printf("calls %d\n",pcalls);int b[]={5,1,4,2,3};memcpy(W,b,sizeof b);wn=5;pcalls=0;qs2(W,0,4);printf("calls %d\n",pcalls);}
 printf("== R2-14 selection\n"); {int a[]={29,10,14,37,13};sel(a,5,1);}
 printf("== R2-15 hash\n"); {int k[]={12,22,32,42};hquad(k,4);int d[]={15,25,35};hdbl(d,3);int a[]={3,7,11,15,19,23,27};bsearch_trace(a,7,19);}
 printf("== R2-s2 stack MAX3\n"); {MAXS=3;top=-1;full=0;memset(stack,0,sizeof stack);for(int i=1;i<=9;i++){if(i%3==0)printf("%d ",pop());else push(i);}printf("%d \n",peek());sprint();printf("full%d s2=%d top%d\n",full,stack[2],top);}
 printf("== R2-s3 cq size\n"); {front=rear=0;qfull=0;memset(queue,0,sizeof queue);for(int i=1;i<=4;i++)enqueue(i);for(int i=0;i<3;i++)dequeue();for(int i=5;i<=8;i++)enqueue(i);printf("\n%d\n",size());qprint();for(int i=0;i<5;i++)printf("%d ",queue[i]);printf(" f%d r%d full%d\n",front,rear,qfull);}
 printf("== R2-s4 BST\n"); {T*r=NULL;int s[]={45,25,65,15,35,55,75,30,40,25,60};for(int i=0;i<11;i++)r=bins(r,s[i]);path(r,40);r=bdel(r,25);pre(r);printf("\n");r=bdel(r,65);pre(r);printf(" rootR=%d\n",r->right->data);}
 printf("== R2-s5 directed BFS\n"); {int a[7][4]={{1,4,-1},{3,-1},{0,5,-1},{4,2,-1},{1,-1},{0,3,-1},{5,-1}};lst(7,a);BFS(2);printf("front%d rear%d visited6=%d\n",BF,BR,visited[6]);}
 return 0;}
