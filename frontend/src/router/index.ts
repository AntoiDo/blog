import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import ArticlesView from '../views/ArticlesView.vue'
import ArticleDetailView from '../views/ArticleDetailView.vue'
import PlaylistsView from '../views/PlaylistsView.vue'
import LinksView from '../views/LinksView.vue'
import AboutView from '../views/AboutView.vue'
import AdminView from '../views/AdminView.vue'

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(_to, _from, savedPosition) {
    if (savedPosition) return savedPosition
    return { top: 0 }
  },
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/articles', name: 'articles', component: ArticlesView },
    { path: '/articles/:slug', name: 'article-detail', component: ArticleDetailView },
    { path: '/playlists', name: 'playlists', component: PlaylistsView },
    { path: '/links', name: 'links', component: LinksView },
    { path: '/about', name: 'about', component: AboutView },
    { path: '/admin', name: 'admin', component: AdminView },
  ],
})

export default router
