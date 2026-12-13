// Included inside namespace shadows after Scene. Preserve the AABB oracle:
// each visible element below is one real caster. Never exceed maxCasters.
inline int galleryKind(const Scene& s) {
    return s.id == "cedar-gate" ? 1 : s.id == "sun-court" ? 2 : 0;
}
struct Shot { glm::vec3 target; float yaw, pitch, distance; };
inline Shot shot(const Scene& s, int preset) {
    if (s.id == "cedar-gate")
        return preset == 0 ? Shot{{-.24f,1.66f,-.48f},-.39f,.245f,9.28f}
                           : Shot{{-1.08f,.50f,-.96f},-.71f,.64f,7.40f};
    if (s.id == "sun-court")
        return preset == 0 ? Shot{{-.48f,1.35f,-.54f},-.64f,.28f,9.24f}
                           : Shot{{-.74f,.50f,.20f},.47f,.69f,7.1f};
    return {s.target,-2.1f,preset == 0 ? .65f : 1.25f,preset == 0 ? 16.f : 14.f};
}

inline void buildGallery(Scene& s) {
    using V = glm::vec3;
    auto part=[&](V center,V size,V pigment,int group=0) {
        s.boxes.push_back({center-size*.5f,center+size*.5f,pigment,group});
    };
    const V ink{.026f,.035f,.043f}, stone{.40f,.38f,.34f}, bone{.82f,.72f,.55f},
        lacquer{.66f,.058f,.016f}, bronze{.83f,.42f,.08f}, timber{.34f,.122f,.045f};
    if(s.id=="cedar-gate") {
        for(float side : {-1.f,1.f}) {
            float x=side*1.83f;
            part({x,.13f,0},{.74f,.26f,.74f},stone);
            part({x,.51f,0},{.47f,.50f,.47f},ink);
            part({x,.79f,0},{.44f,.06f,.44f},bronze);
            part({x,2.52f,0},{.39f,3.40f,.39f},lacquer);
            part({x,4.14f,0},{.59f,.16f,.60f},ink,1);
            // Capped stone lanterns break the high beam's shadow near the ground.
            float u=3.38f*side,z=side<0?-1.98f:1.55f;
            part({u,.12f,z},{.79f,.24f,.79f},stone);
            part({u,.59f,z},{.32f,.70f,.32f},stone);
            part({u,1.f,z},{.66f,.12f,.66f},ink);
            part({u,1.32f,z},{.51f,.52f,.51f},bone);
            part({u,1.65f,z},{.89f,.14f,.89f},ink);
            part({u,1.79f,z},{.59f,.14f,.59f},ink);
            part({u,1.92f,z},{.20f,.12f,.20f},bronze);
        }
        part({0,3.30f,0},{5.62f,.22f,.30f},lacquer,1);
        part({0,3.75f,0},{.43f,.68f,.27f},lacquer,1);
        part({0,4.34f,0},{6.35f,.24f,.49f},lacquer,1);
        part({0,4.555f,0},{6.68f,.19f,.68f},ink,1);
        part({0,3.79f,.17f},{.48f,.86f,.08f},bronze,1);
        part({0,3.79f,.22f},{.39f,.76f,.04f},ink,1);
    } else {
        for(float x : {-2.92f,2.92f})for(float z : {-2.02f,2.02f}){
            part({x,.14f,z},{.68f,.28f,.68f},stone);
            part({x,1.99f,z},{.35f,3.42f,.35f},bone);
            part({x,3.79f,z},{.62f,.18f,.61f},stone);
        }
        for(float z : {-2.02f,2.02f})part({0,4.02f,z},{7.50f,.28f,.34f},timber,1);
        for(int i=-5;i<=5;++i)part({.668f*i,4.29f,0},{.26f,.26f,5.64f},timber,1);
        part({1.47f,.36f,-.91f},{.32f,.72f,.72f},stone);
        part({-1.47f,.36f,-.91f},{.32f,.72f,.72f},stone);
        part({0,.825f,-.91f},{3.99f,.21f,.98f},bone);
        part({0,.45f,-3.93f},{11.f,.9f,.35f},bone);
        part({0,.98f,-3.93f},{11.35f,.16f,.54f},timber);
        part({4.98f,.54f,-.22f},{.36f,1.08f,7.08f},bone);
        part({4.98f,1.16f,-.22f},{.52f,.16f,7.26f},timber);
    }
    if(s.boxes.size()>maxCasters)throw std::logic_error("Gallery exceeds analytic reference capacity");
    s.target=shot(s,0).target;
}
